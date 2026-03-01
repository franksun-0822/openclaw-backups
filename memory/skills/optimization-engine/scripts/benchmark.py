#!/usr/bin/env python3
"""
性能基准测试
测量优化引擎各模块的响应时间
"""

import sys
import time
import statistics
sys.path.insert(0, '/Users/sunhongliang/.openclaw/workspace/memory')

from optimization_engine import OptimizationEngine

def benchmark():
    """性能基准测试"""
    
    engine = OptimizationEngine()
    
    iterations = 100
    
    print("="*60)
    print("优化引擎性能基准测试")
    print(f"迭代次数: {iterations}")
    print("="*60)
    
    # 测试1: 快速路由
    times = []
    for _ in range(iterations):
        start = time.time()
        engine.fast_route("继续")
        times.append((time.time() - start) * 1000)
    
    print(f"\n1. 快速路由")
    print(f"   平均: {statistics.mean(times):.3f}ms")
    print(f"   P95: {sorted(times)[int(iterations*0.95)]:.3f}ms")
    print(f"   最小: {min(times):.3f}ms")
    print(f"   最大: {max(times):.3f}ms")
    
    # 测试2: 思考链判断
    times = []
    for _ in range(iterations):
        start = time.time()
        engine.should_show_thinking("分析一下市场")
        times.append((time.time() - start) * 1000)
    
    print(f"\n2. 思考链判断")
    print(f"   平均: {statistics.mean(times):.3f}ms")
    print(f"   P95: {sorted(times)[int(iterations*0.95)]:.3f}ms")
    
    # 测试3: 虚拟Agent分工
    times = []
    for _ in range(iterations):
        start = time.time()
        engine.get_virtual_agents("设计系统架构")
        times.append((time.time() - start) * 1000)
    
    print(f"\n3. 虚拟Agent分工")
    print(f"   平均: {statistics.mean(times):.3f}ms")
    print(f"   P95: {sorted(times)[int(iterations*0.95)]:.3f}ms")
    
    # 统计信息
    print(f"\n4. 引擎统计")
    stats = engine.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("="*60)

if __name__ == "__main__":
    benchmark()
