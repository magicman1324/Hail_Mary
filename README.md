# 🚀 洛基语音智能体 - Hail_Mary

基于纯国产技术栈的Voice-in, Voice-out语音交互智能体系统，灵感来自《挽救计划》中的外星人洛基。

## 🌟 项目特色

- **100% 国产化技术栈**：完全弃用OpenAI生态，使用国产API
- **语音交互**：完整的语音输入、AI思考、语音输出流程
- **科幻角色扮演**：模拟《挽救计划》中的外星人洛基
- **Web界面**：基于Gradio的友好交互界面

## 🛠️ 技术栈

| 组件 | 技术选型 | 用途 |
|------|----------|------|
| **前端界面** | `gradio` | Web交互界面，支持录音和播放 |
| **STT (耳朵)** | 阿里 `dashscope` | 语音转文本（通义千问语音识别API） |
| **LLM (大脑)** | `deepseek-chat` | 智能对话模型（通过OpenAI兼容接口） |
| **TTS (嘴巴)** | `edge-tts` | 文本转语音（微软免费语音合成） |
| **音频处理** | `pydub` | 音频格式转换和兼容性处理 |

## 📁 项目结构

```
Hail_Mary/
├── app.py              # 主程序文件，包含所有核心逻辑
├── requirements.txt    # Python依赖包列表
├── run.py             # 快速启动脚本
├── README.md          # 项目说明文档
├── deepseek.txt       # DeepSeek API密钥（需手动添加）
└── dashscope.txt      # 阿里Dashscope API密钥（需手动添加）
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置API密钥（❗重要：安全配置）

#### 方法一：使用模板文件（推荐）
项目已包含模板文件，按以下步骤操作：

1. **获取API密钥**：
   - DeepSeek API密钥：[访问官网获取](https://platform.deepseek.com/)
   - 阿里Dashscope API密钥：[访问控制台获取](https://dashscope.aliyun.com/)

2. **创建密钥文件**：
   ```bash
   # 复制模板文件
   cp deepseek.template.txt deepseek.txt
   cp dashscope.template.txt dashscope.txt

   # Windows系统使用：
   copy deepseek.template.txt deepseek.txt
   copy dashscope.template.txt dashscope.txt
   ```

3. **编辑密钥文件**：
   - 打开 `deepseek.txt`，将 `sk-your_deepseek_api_key_here` 替换为你的真实DeepSeek API密钥
   - 打开 `dashscope.txt`，将 `sk-your_dashscope_api_key_here` 替换为你的真实Dashscope API密钥

#### 方法二：手动创建文件
如果模板文件不存在，手动创建：

1. **创建 deepseek.txt**：
   ```txt
   # 将以下内容替换为你的真实DeepSeek API密钥
   sk-你的_deepseek_api_密钥
   ```

2. **创建 dashscope.txt**：
   ```txt
   # 将以下内容替换为你的真实Dashscope API密钥
   sk-你的_dashscope_api_密钥
   ```

#### 🔒 安全提醒
- ❗ **不要提交** `deepseek.txt` 和 `dashscope.txt` 到Git仓库
- ✅ 这些文件已被 `.gitignore` 排除
- ✅ 模板文件 `.template.txt` 可以安全提交
- 🛡️ 真实密钥文件只保存在本地

### 3. 运行程序

```bash
# 方式1：使用快速启动脚本
python run.py

# 方式2：直接运行主程序
python app.py
```

### 4. 访问界面

程序启动后，在浏览器中打开：http://localhost:7860

## 💡 使用流程

1. **录音**：点击界面中的录音按钮开始说话
2. **发送**：点击"发送语音"按钮提交
3. **处理流程**：
   - STT：语音转文字（阿里Dashscope）
   - LLM：AI思考回复（DeepSeek）
   - TTS：文字转语音（edge-tts）
4. **播放**：系统自动播放AI的语音回复

## 🎭 角色设定

AI被设定为《挽救计划》中的外星人洛基：
- **身份**：来自波江座恒星系的硅基外星人
- **性格**：极其聪明、直接，带有理工科的严谨
- **称呼**：喜欢用"大帝，"作为称呼的开头
- **背景**：你的好朋友是地球人

## 🔧 配置说明

### API配置位置

在 `app.py` 文件中找到以下配置部分：

```python
# API 密钥配置
DEEPSEEK_API_KEY = ""  # 从deepseek.txt读取
DASHSCOPE_API_KEY = ""   # 从dashscope.txt读取

# DeepSeek API 配置
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat"
```

### 音频配置

```python
# TTS语音配置
VOICE = 'zh-CN-XiaoxiaoNeural'  # 中文女性声音
SAMPLE_RATE = 16000  # 音频采样率
```

## 🐛 常见问题

### Q: 语音识别不准确？
A: 尝试：
1. 在安静环境中录音
2. 说话清晰、语速适中
3. 检查网络连接

### Q: API密钥无效？
A: 确保：
1. 密钥文件格式正确（无多余空格）
2. API密钥未过期
3. 有足够的API额度

### Q: 音频无法播放？
A: 尝试：
1. 检查浏览器音频权限
2. 更新浏览器到最新版本
3. 尝试使用Chrome浏览器

## 📝 开发说明

### 代码结构

- `transcribe_audio()`: STT语音转文本
- `chat_with_llm()`: LLM智能对话
- `generate_speech()`: TTS文本转语音
- `process_audio()`: 完整流程处理
- `create_interface()`: Gradio界面构建

### 音频处理

使用 `pydub` 处理音频格式兼容性：
- 统一转换为WAV格式
- 标准化采样率（16000Hz）
- 单声道处理

## 📄 许可证

MIT License

## 🙏 致谢

- 灵感来源：《挽救计划》（Project Hail Mary）by Andy Weir
- 技术支持：DeepSeek、阿里云、微软edge-tts
- Web框架：Gradio

## 📞 联系

如有问题或建议，请提交Issue或Pull Request。

---

**🌌 开始与外星人洛基对话吧！**