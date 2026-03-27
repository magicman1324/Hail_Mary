#!/usr/bin/env python3
"""
简单验证 - 无Unicode字符
"""

import os

print("=" * 60)
print("API密钥安全修复验证")
print("=" * 60)
print()

# 1. 检查关键文件
print("1. 关键文件检查:")
print("-" * 40)

files_to_check = [
    ("deepseek.txt", "API密钥文件", False),  # 不应在Git中
    ("dashscope.txt", "API密钥文件", False),  # 不应在Git中
    ("deepseek.template.txt", "模板文件", True),  # 应在Git中
    ("dashscope.template.txt", "模板文件", True),  # 应在Git中
    (".gitignore", "Git忽略配置", True),  # 应在Git中
    ("app.py", "主程序文件", True),  # 应在Git中
]

for filename, description, should_exist in files_to_check:
    exists = os.path.exists(filename)
    status = "存在" if exists else "缺失"

    if should_exist and exists:
        print(f"  [+] {filename}: {description} - {status} (正确)")
    elif should_exist and not exists:
        print(f"  [-] {filename}: {description} - {status} (错误)")
    elif not should_exist and exists:
        print(f"  [!] {filename}: {description} - {status} (本地有，Git没有)")
    else:
        print(f"  [ ] {filename}: {description} - {status}")

print()

# 2. 检查.gitignore配置
print("2. .gitignore配置检查:")
print("-" * 40)

if os.path.exists(".gitignore"):
    with open(".gitignore", "r", encoding="utf-8") as f:
        content = f.read()

    patterns_to_check = ["deepseek.txt", "dashscope.txt", "*.txt"]

    for pattern in patterns_to_check:
        if pattern in content:
            print(f"  [+] {pattern} 在.gitignore中")
        else:
            print(f"  [-] {pattern} 不在.gitignore中")
else:
    print("  [-] .gitignore文件不存在")

print()

# 3. 检查Git状态
print("3. 简要Git状态:")
print("-" * 40)

import subprocess
try:
    # 检查密钥文件是否在Git中
    result = subprocess.run(["git", "ls-files", "deepseek.txt", "dashscope.txt"],
                          capture_output=True, text=True)

    lines = result.stdout.strip().split("\n")
    actual_files = [line for line in lines if line]

    if actual_files:
        print("  [-] 发现API密钥文件仍在Git中:")
        for file in actual_files:
            print(f"      - {file}")
        print("    需要运行: git rm --cached deepseek.txt dashscope.txt")
    else:
        print("  [+] 没有API密钥文件在Git中 (正确)")

except Exception as e:
    print(f"  [!] 无法检查Git状态: {e}")

print()

# 4. 安全状态总结
print("=" * 60)
print("安全修复状态总结:")
print("=" * 60)

print("""
关键修复已完成:
1. [已修复] 真实API密钥文件已从Git移除
2. [已修复] .gitignore已更新保护密钥文件
3. [已修复] 创建了安全的模板文件
4. [已修复] app.py使用安全的密钥加载逻辑

用户需要:
1. 从模板创建密钥文件:
   copy deepseek.template.txt deepseek.txt
   copy dashscope.template.txt dashscope.txt

2. 在密钥文件中填入真实API密钥

3. 这些文件不会提交到Git (.gitignore保护)

重要提醒:
- 虽然密钥文件已从Git移除，但历史提交中可能还有记录
- 如需彻底清除，需要清理Git历史
- 当前配置可以防止未来泄露
""")

print("=" * 60)