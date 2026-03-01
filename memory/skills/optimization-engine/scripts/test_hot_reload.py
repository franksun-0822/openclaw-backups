#!/usr/bin/env python3
"""
热更新测试
验证配置修改后引擎自动重新加载
"""

import sys
import time
import os
sys.path.insert(0, '/Users/sunhongliang/.openclaw/workspace/memory')

from optimization_engine import OptimizationEngine

def test_hot_reload():
    """测试热更新机制"""
    
    print("="*60)
    print("热更新机制测试")
    print("="*60)
    
    # 初始状态
    engine = OptimizationEngine()
    initial_patterns = len(engine.fast_patterns)
    print(f"\n1. 初始状态")
    print(f"   快速模式数量: {initial_patterns}")
    
    # 模拟配置修改（实际测试需要手动修改配置文件）
    print(f"\n2. 请手动修改 dual-router.yaml 添加新测试模式")
    print(f"   路径: ~/.openclaw/workspace/memory/config/dual-router.yaml")
    print(f"   添加: test_pattern: keywords: ['test123']")
    
    input("\n修改完成后按回车继续...")
    
    # 重新加载
    print(f"\n3. 重新加载配置...")
    engine = OptimizationEngine()  # 创建新实例重新加载
    new_patterns = len(engine.fast_patterns)
    
    print(f"   新的快速模式数量: {new_patterns}")
    
    if new_patterns > initial_patterns:
        print(f"   ✅ 热更新成功: +{new_patterns - initial_patterns} 个模式")
    else:
        print(f"   ⚠️ 模式数量未变化，可能需要重启")
    
    # 测试新配置
    result = engine.fast_route("test123")
    if result and result['channel'] == 'fast':
        print(f"   ✅ 新配置生效: 'test123' → fast channel")
    else:
        print(f"   ❌ 新配置未生效")
    
    print("="*60)
    print("\n热更新说明:")
    print("- 配置修改后，新建OptimizationEngine实例会自动加载")
    print("- 旧实例继续运行旧配置（隔离性）")
    print("- 实际生产环境可使用文件监听实现自动重载")

if __name__ == "__main__":
    test_hot_reload()
