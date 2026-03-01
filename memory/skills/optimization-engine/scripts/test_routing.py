#!/usr/bin/env python3
"""
快速路由测试脚本
测试双层路由的命中率和性能
"""

import sys
import time
sys.path.insert(0, '/Users/sunhongliang/.openclaw/workspace/memory')

from optimization_engine import OptimizationEngine, quick_route

def test_routing():
    """测试路由功能"""
    
    test_cases = [
        # (查询, 期望通道)
        ("继续", "fast"),
        ("然后呢", "fast"),
        ("总结一下", "fast"),
        ("用表格", "fast"),
        ("之前的项目", "fast"),
        ("分析一下AI宠物市场", "slow"),
        ("设计一个系统架构", "slow"),
        ("写一个Python函数", "slow"),
    ]
    
    engine = OptimizationEngine()
    
    print("="*60)
    print("双层路由测试")
    print("="*60)
    
    fast_count = 0
    total_time = 0
    
    for query, expected in test_cases:
        start = time.time()
        result = engine.fast_route(query)
        elapsed = (time.time() - start) * 1000
        total_time += elapsed
        
        channel = result['channel'] if result else 'slow'
        
        if result:
            fast_count += 1
            status = "✅" if channel == expected else "⚠️"
            print(f"{status} '{query[:20]}...' → {channel} ({elapsed:.2f}ms)")
        else:
            print(f"  '{query[:20]}...' → slow ({elapsed:.2f}ms)")
    
    print("="*60)
    print(f"快速通道命中率: {fast_count}/{len(test_cases)} ({fast_count/len(test_cases)*100:.0f}%)")
    print(f"平均路由时间: {total_time/len(test_cases):.2f}ms")
    print("="*60)

if __name__ == "__main__":
    test_routing()
