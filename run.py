#!/usr/bin/env python3
"""
快速启动脚本 - 洛基语音智能体
"""

import subprocess
import sys
import os

def check_dependencies():
    """检查依赖是否已安装"""
    required = ['gradio', 'dashscope', 'openai', 'edge-tts', 'pydub']
    missing = []

    for package in required:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)

    return missing

def main():
    print("=" * 50)
    print("🚀 洛基语音智能体 - 启动器")
    print("=" * 50)

    # 检查依赖
    missing_deps = check_dependencies()
    if missing_deps:
        print(f"\n❌ 缺少依赖包: {', '.join(missing_deps)}")
        print("请运行以下命令安装依赖：")
        print("pip install -r requirements.txt")
        return

    print("\n✅ 所有依赖已安装")
    print("📁 项目目录:", os.path.abspath("."))
    print("\n正在启动服务器...")

    # 启动主程序
    try:
        import app
        print("\n如需手动启动，请运行: python app.py")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        print("\n请直接运行: python app.py")

if __name__ == "__main__":
    main()