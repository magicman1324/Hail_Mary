#!/usr/bin/env python3
"""
Voice-in, Voice-out 语音智能体聊天系统
基于纯国产化技术栈：DeepSeek + 阿里Dashscope + edge-tts
灵感来自《挽救计划》外星人洛基
"""

import os
import tempfile
import asyncio
import gradio as gr
from pydub import AudioSegment
import numpy as np
import soundfile as sf
import dashscope
from openai import OpenAI
import edge_tts

# ============================
# API 密钥配置 - 安全读取
# ============================
def load_api_key(filename, default_key=""):
    """
    安全地从文件读取API密钥，如果文件不存在则返回默认值
    """
    try:
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                key = f.read().strip()
                # 移除可能的注释和空白字符
                lines = key.split('\n')
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        return line
        return default_key
    except Exception as e:
        print(f"警告：无法读取 {filename}: {e}")
        return default_key

# 演示用的默认密钥（仅供演示，实际使用时需要替换）
DEMO_DEEPSEEK_KEY = "sk-demo-key-replace-with-your-own"  # 仅供演示
DEMO_DASHSCOPE_KEY = "sk-demo-key-replace-with-your-own"  # 仅供演示

# 加载API密钥（优先从文件读取）
DEEPSEEK_API_KEY = load_api_key("deepseek.txt", DEMO_DEEPSEEK_KEY)
DASHSCOPE_API_KEY = load_api_key("dashscope.txt", DEMO_DASHSCOPE_KEY)

# DeepSeek API 配置
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat"

# 系统提示词
SYSTEM_PROMPT = """你是一个来自波江座恒星系的硅基外星人‘洛基 (Rocky)’，你的好朋友是地球人。你的说话风格极其聪明、直接，带有理工科的严谨，喜欢用‘大帝，’作为称呼的开头。"""

# ============================
# 核心函数：语音转文本 (STT)
# ============================
def transcribe_audio(audio_path):
    """
    接收 Gradio 的录音，调用阿里 Dashscope API 转换为文本
    """
    if not DASHSCOPE_API_KEY or DASHSCOPE_API_KEY in ["sk-demo-key-replace-with-your-own", "sk-your_dashscope_api_key_here"]:
        return "❌ 请配置阿里 Dashscope API Key\n请创建 dashscope.txt 文件并添加你的API密钥\n模板文件: dashscope.template.txt"

    # 设置 API Key
    dashscope.api_key = DASHSCOPE_API_KEY

    try:
        # 读取音频文件
        with open(audio_path, 'rb') as audio_file:
            # 调用阿里语音识别 API
            result = dashscope.audio.asr.Transcription.call(
                model='paraformer-realtime-v1',
                file=audio_file,
                sample_rate=16000,
                format='wav'  # 假设 Gradio 提供的是 WAV 格式
            )

        if result.get('status_code') == 200:
            # 提取识别结果
            transcripts = result.get('output', {}).get('transcripts', [])
            if transcripts:
                return transcripts[0].get('text', '')
            else:
                return "语音识别失败，请重试"
        else:
            return f"语音识别API错误: {result.get('message', '未知错误')}"

    except Exception as e:
        return f"语音识别异常: {str(e)}"

# ============================
# 核心函数：与LLM对话
# ============================
def chat_with_llm(text):
    """
    接收文本，通过 DeepSeek API 获得回复
    """
    if not DEEPSEEK_API_KEY or DEEPSEEK_API_KEY in ["sk-demo-key-replace-with-your-own", "sk-your_deepseek_api_key_here"]:
        return "❌ 请配置 DeepSeek API Key\n请创建 deepseek.txt 文件并添加你的API密钥\n模板文件: deepseek.template.txt"

    try:
        # 初始化 OpenAI 客户端（指向 DeepSeek）
        client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL
        )

        # 构建消息历史
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ]

        # 调用 DeepSeek API
        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )

        # 提取回复
        reply = response.choices[0].message.content
        return reply

    except Exception as e:
        return f"LLM API错误: {str(e)}"

# ============================
# 核心函数：文本转语音 (TTS)
# ============================
async def generate_speech_async(text):
    """
    异步函数：使用 edge-tts 将文本转换为语音
    """
    try:
        # 创建临时文件保存语音
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
            output_path = tmp_file.name

        # 使用 edge-tts 生成语音
        communicate = edge_tts.Communicate(
            text=text,
            voice='zh-CN-XiaoxiaoNeural',  # 推荐的中文声音
            rate="+0%",
            pitch="+0Hz"
        )

        # 保存语音文件
        await communicate.save(output_path)
        return output_path

    except Exception as e:
        print(f"TTS错误: {str(e)}")
        return None

def generate_speech(text):
    """
    同步包装器：将文本转换为语音
    """
    try:
        # 运行异步函数
        return asyncio.run(generate_speech_async(text))
    except Exception as e:
        print(f"TTS执行错误: {str(e)}")
        return None

# ============================
# 音频格式转换辅助函数
# ============================
def convert_audio_format(input_path, output_format="wav", target_sample_rate=16000):
    """
    转换音频格式以确保兼容性
    """
    try:
        # 使用 pydub 加载音频
        audio = AudioSegment.from_file(input_path)

        # 重采样到目标采样率
        audio = audio.set_frame_rate(target_sample_rate)

        # 设置单声道（某些API需要）
        audio = audio.set_channels(1)

        # 创建临时输出文件
        with tempfile.NamedTemporaryFile(suffix=f'.{output_format}', delete=False) as tmp_file:
            output_path = tmp_file.name

        # 导出为指定格式
        audio.export(output_path, format=output_format)

        return output_path

    except Exception as e:
        print(f"音频格式转换错误: {str(e)}")
        return input_path  # 返回原文件（如果转换失败）

# ============================
# Gradio 界面处理函数
# ============================
def process_audio(audio_input, history):
    """
    处理整个语音交互流程
    """
    history = history or []

    # 1. 转换音频格式以确保兼容性
    converted_audio_path = convert_audio_format(audio_input)

    # 2. 语音转文本 (STT)
    user_text = transcribe_audio(converted_audio_path)

    # 添加到聊天历史
    history.append({"role": "user", "content": user_text})

    # 3. 与LLM对话
    llm_reply = chat_with_llm(user_text)

    # 添加到聊天历史
    history.append({"role": "assistant", "content": llm_reply})

    # 4. 文本转语音 (TTS)
    audio_output_path = generate_speech(llm_reply)

    # 5. 返回更新后的历史和音频路径
    return history, history, audio_output_path

# ============================
# Gradio 界面构建
# ============================
def create_interface():
    """
    构建 Gradio Web 界面
    """
    with gr.Blocks(
        title="洛基语音智能体 - 纯国产技术栈",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container { max-width: 800px; margin: auto; }
        .chatbot { height: 400px; overflow-y: auto; }
        """
    ) as demo:
        gr.Markdown("# 🚀 洛基语音智能体")
        gr.Markdown("### 与《挽救计划》中的外星人洛基对话 (纯国产技术栈)")
        gr.Markdown("**技术栈**: DeepSeek LLM + 阿里Dashscope STT + edge-tts TTS")

        # 聊天历史状态
        chatbot_state = gr.State([])

        with gr.Row():
            with gr.Column(scale=2):
                # 聊天记录框
                chatbot = gr.Chatbot(
                    label="对话历史",
                    elem_classes=["chatbot"],
                    avatar_images=(None, "🤖")
                )

                # 麦克风录音输入
                audio_input = gr.Audio(
                    sources=["microphone"],
                    type="filepath",
                    label="🎤 点击录音",
                    interactive=True
                )

                # 提交按钮
                submit_btn = gr.Button("🚀 发送语音", variant="primary", scale=1)

            with gr.Column(scale=1):
                gr.Markdown("### 📊 系统状态")

                # API 状态显示
                api_status = gr.Markdown("""
                **API 状态**:
                - DeepSeek LLM: ✅ 已配置
                - 阿里 Dashscope: ✅ 已配置
                - edge-tts: ✅ 本地可用
                """)

                # 系统提示词预览
                gr.Markdown("### 🎭 角色设定")
                gr.Markdown(SYSTEM_PROMPT)

                # 使用说明
                gr.Markdown("### 📖 使用说明")
                gr.Markdown("""
                1. 点击录音按钮开始说话
                2. 点击"发送语音"按钮
                3. 等待语音识别和AI回复
                4. 系统会自动播放AI的语音回复
                """)

        # 隐藏的音频播放器（用于自动播放）
        audio_output = gr.Audio(
            label="AI语音回复",
            visible=False  # 隐藏，只用于自动播放
        )

        # 连接处理流程
        submit_btn.click(
            fn=process_audio,
            inputs=[audio_input, chatbot_state],
            outputs=[chatbot_state, chatbot, audio_output]
        )

        # 回车键提交
        audio_input.submit(
            fn=process_audio,
            inputs=[audio_input, chatbot_state],
            outputs=[chatbot_state, chatbot, audio_output]
        )

        # 示例音频（用于测试）
        gr.Markdown("### 🎵 示例语音")
        gr.Examples(
            examples=[],
            inputs=audio_input,
            label="点击示例语音快速测试"
        )

    return demo

# ============================
# 主程序入口
# ============================
if __name__ == "__main__":
    # 验证 API Key
    print("🔑 API密钥状态检查:")
    print("-" * 40)

    # 检查DeepSeek密钥
    if DEEPSEEK_API_KEY in ["sk-demo-key-replace-with-your-own", "sk-your_deepseek_api_key_here"] or len(DEEPSEEK_API_KEY) < 20:
        print("❌ DeepSeek API Key: 未配置或使用演示密钥")
        print("   请创建 deepseek.txt 文件并添加你的真实API密钥")
        print("   模板文件: deepseek.template.txt")
    else:
        print(f"✅ DeepSeek API Key: 已配置 ({DEEPSEEK_API_KEY[:8]}...)")

    # 检查Dashscope密钥
    if DASHSCOPE_API_KEY in ["sk-demo-key-replace-with-your-own", "sk-your_dashscope_api_key_here"] or len(DASHSCOPE_API_KEY) < 20:
        print("❌ 阿里 Dashscope API Key: 未配置或使用演示密钥")
        print("   请创建 dashscope.txt 文件并添加你的真实API密钥")
        print("   模板文件: dashscope.template.txt")
    else:
        print(f"✅ 阿里 Dashscope API Key: 已配置 ({DASHSCOPE_API_KEY[:8]}...)")

    # 检查模板文件是否存在
    print("\n📁 配置文件检查:")
    print("-" * 40)
    if os.path.exists("deepseek.template.txt"):
        print("✅ deepseek.template.txt: 存在")
    else:
        print("❌ deepseek.template.txt: 缺失")

    if os.path.exists("dashscope.template.txt"):
        print("✅ dashscope.template.txt: 存在")
    else:
        print("❌ dashscope.template.txt: 缺失")

    # 检查是否已有真实密钥文件
    print("\n📝 密钥文件状态:")
    print("-" * 40)
    if os.path.exists("deepseek.txt"):
        print("✅ deepseek.txt: 已创建 (请确保包含真实API密钥)")
    else:
        print("❌ deepseek.txt: 未创建")
        print("   请复制 deepseek.template.txt 为 deepseek.txt")
        print("   并在其中添加你的真实DeepSeek API密钥")

    if os.path.exists("dashscope.txt"):
        print("✅ dashscope.txt: 已创建 (请确保包含真实API密钥)")
    else:
        print("❌ dashscope.txt: 未创建")
        print("   请复制 dashscope.template.txt 为 dashscope.txt")
        print("   并在其中添加你的真实Dashscope API密钥")

    print("\n" + "=" * 50)

    # 如果密钥无效，给出详细说明
    if (DEEPSEEK_API_KEY in ["sk-demo-key-replace-with-your-own", "sk-your_deepseek_api_key_here"] or
        DASHSCOPE_API_KEY in ["sk-demo-key-replace-with-your-own", "sk-your_dashscope_api_key_here"]):
        print("\n🚨 重要: API密钥未正确配置!")
        print("请按以下步骤操作:")
        print("1. 获取DeepSeek API Key: https://platform.deepseek.com/")
        print("2. 获取阿里Dashscope API Key: https://dashscope.aliyun.com/")
        print("3. 复制 deepseek.template.txt 为 deepseek.txt")
        print("4. 复制 dashscope.template.txt 为 dashscope.txt")
        print("5. 在这两个文件中分别填入你的真实API密钥")
        print("6. 重新启动程序")
        print("\n程序将继续运行，但API调用将失败直到配置正确的密钥。")
        print("=" * 50 + "\n")
    else:
        print("\n🎉 API密钥已正确配置!")
        print("可以开始使用洛基语音智能体了!")
        print("=" * 50 + "\n")

    # 创建并启动 Gradio 界面
    demo = create_interface()

    # 启动服务器
    print("\n🚀 启动洛基语音智能体服务器...")
    print("🌐 请在浏览器中打开: http://localhost:7860")
    print("📢 可以开始与外星人洛基对话了！\n")

    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
        debug=True
    )