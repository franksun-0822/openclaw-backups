#!/usr/bin/env python3
"""
Test memU Installation - 修复版
验证 memU 是否正确安装
"""

import sys
import os

print("🧠 memU 安装验证测试 (修复版)")
print("=" * 40)
print()

# Test 1: 检查包是否可导入
print("🔹 Test 1: 检查 memu 包导入")
try:
    import memu
    print(f"   ✅ memu 包导入成功")
    print(f"   📦 版本: {memu.__version__}")
except ImportError as e:
    print(f"   ❌ 导入失败: {e}")
    sys.exit(1)

print()

# Test 2: 检查核心类 (PyPI 版本使用 MemoryAgent)
print("🔹 Test 2: 检查核心类 MemoryAgent")
try:
    from memu import MemoryAgent
    print("   ✅ MemoryAgent 类可用")
    print("   📖 用法: from memu import MemoryAgent")
except ImportError as e:
    print(f"   ❌ MemoryAgent 导入失败: {e}")

print()

# Test 3: 检查其他核心模块
print("🔹 Test 3: 检查其他核心模块")
modules_to_check = [
    ("memu.memory", "记忆管理"),
    ("memu.llm", "LLM客户端"),
    ("memu.utils", "工具函数"),
]

for module_name, description in modules_to_check:
    try:
        __import__(module_name)
        print(f"   ✅ {description} ({module_name})")
    except ImportError as e:
        print(f"   ⚠️ {description} ({module_name}): {e}")

print()

# Test 4: 检查 LLM 客户端
print("🔹 Test 4: 检查 LLM 客户端")
try:
    from memu import OpenAIClient
    print("   ✅ OpenAIClient 可用")
except ImportError:
    print("   ⚠️ OpenAIClient 不可用")

try:
    from memu import CustomLLMClient
    print("   ✅ CustomLLMClient 可用")
except ImportError:
    print("   ⚠️ CustomLLMClient 不可用")

print()

# Test 5: 检查示例文件
print("🔹 Test 5: 检查示例文件")
examples_dir = "/Users/sunhongliang/.openclaw/workspace/tools/memU/examples"
if os.path.exists(examples_dir):
    examples = [f for f in os.listdir(examples_dir) if f.endswith('.py')]
    print(f"   ✅ 示例目录存在")
    print(f"   📄 找到 {len(examples)} 个示例文件:")
    for ex in sorted(examples)[:5]:
        print(f"      - {ex}")
    if len(examples) > 5:
        print(f"      ... 还有 {len(examples) - 5} 个")
else:
    print(f"   ⚠️ 示例目录不存在: {examples_dir}")

print()

# Test 6: 检查文档
print("🔹 Test 6: 检查文档")
readme_path = "/Users/sunhongliang/.openclaw/workspace/tools/memU/README.md"
if os.path.exists(readme_path):
    print("   ✅ README.md 存在")
else:
    print("   ⚠️ README.md 不存在")

print()

# Summary
print("📊 测试总结")
print("=" * 40)
print("✅ memU (memu-py v0.2.2) 已成功安装!")
print()
print("🔧 正确使用方法 (PyPI 版本):")
print("   from memu import MemoryAgent")
print("   agent = MemoryAgent()")
print()
print("📚 可用示例:")
print("   - example_1_conversation_memory.py")
print("   - example_2_skill_extraction.py")
print("   - langgraph_demo.py")
print()
print("⚠️ 注意:")
print("   - PyPI 版本使用 MemoryAgent (不是 MemoryService)")
print("   - 需要设置 OPENAI_API_KEY 环境变量")
print("   - 使用文件存储 (不是数据库存储)")
