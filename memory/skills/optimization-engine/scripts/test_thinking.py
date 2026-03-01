#!/usr/bin/env python3
"""
思考链测试脚本
验证思考链分级显示逻辑
"""

import sys
sys.path.insert(0, '/Users/sunhongliang/.openclaw/workspace/memory')

from optimization_engine import OptimizationEngine

def test_thinking_chain():
    """测试思考链生成"""
    
    test_queries = [
        ("好的", "simple"),
        ("继续", "simple"),
        ("查一下AI宠物", "medium"),
        ("分析一下市场趋势", "complex"),
        ("设计一个完整的系统架构方案", "complex"),
    ]
    
    engine = OptimizationEngine()
    
    print("="*60)
    print("思考链分级测试")
    print("="*60)
    
    for query, expected_complexity in test_queries:
        should_show = engine.should_show_thinking(query)
        agents = engine.get_virtual_agents(query)
        
        if should_show and len(agents) > 1:
            complexity = "complex"
        elif should_show:
            complexity = "medium"
        else:
            complexity = "simple"
        
        status = "✅" if complexity == expected_complexity else "❌"
        
        print(f"{status} '{query}'")
        print(f"   复杂度: {complexity} (期望: {expected_complexity})")
        print(f"   显示思考链: {should_show}")
        print(f"   Agent数量: {len(agents)}")
        
        if agents:
            print(f"   Agents: {[a['name'] for a in agents]}")
        print()

if __name__ == "__main__":
    test_thinking_chain()
