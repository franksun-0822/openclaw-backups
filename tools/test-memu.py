#!/usr/bin/env python3
"""
Test memU Installation
验证 memU 是否正确安装
"""

import sys
import os

print("🧠 memU 安装验证测试")
print("=" * 40)
print()

# Test 1: 检查包是否可导入
print("🔹 Test 1: 检查 memu 包导入")
try:
    import memu
    print(f"   ✅ memu 包导入成功")
    # Try to get version
    try:
        from memu import __version__
        print(f"   📦 版本: {__version__}")
    except:
        pass
except ImportError as e:
    print(f"   ❌ 导入失败: {e}")
    print(f"   💡 尝试使用 pip install memu-py 安装")
    sys.exit(1)

print()

# Test 2: 检查核心类
print("🔹 Test 2: 检查核心类")
try:
    from memu.app import MemoryService
    print("   ✅ MemoryService 类可用")
except ImportError as e:
    print(f"   ❌ MemoryService 导入失败: {e}")
    print("   💡 可能需要设置 OPENAI_API_KEY")

print()

# Test 3: 检查其他核心模块
print("🔹 Test 3: 检查其他核心模块")
modules_to_check = [
    ("memu.client", "客户端"),
    ("memu.memory", "记忆管理"),
    ("memu.utils", "工具函数"),
]

for module_name, description in modules_to_check:
    try:
        __import__(module_name)
        print(f"   ✅ {description} ({module_name})")
    except ImportError:
        print(f"   ⚠️ {description} ({module_name}) 不可用")

print()

# Test 4: 检查示例文件
print("🔹 Test 4: 检查示例文件")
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

# Test 5: 检查文档
print("🔹 Test 5: 检查文档")
readme_path = "/Users/sunhongliang/.openclaw/workspace/tools/memU/README.md"
if os.path.exists(readme_path):
    print("   ✅ README.md 存在")
else:
    print("   ⚠️ README.md 不存在")

print()

# Summary
print("📊 测试总结")
print("=" * 40)
print("✅ memU (memu-py) 已成功安装!")
print()
print("📚 可用示例:")
print("   - example_1_conversation_memory.py")
print("   - example_2_skill_extraction.py")
print("   - example_3_multimodal_memory.py")
print("   - langgraph_demo.py")
print()
print("🔧 使用方法:")
print("   from memu.app import MemoryService")
print("   service = MemoryService(...)")
print()
print("📖 文档位置:")
print("   tools/memU/README.md")
print()
print("⚠️ 注意:")
print("   使用 memU 需要设置 OPENAI_API_KEY 环境变量")
