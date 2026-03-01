#!/usr/bin/env python3
"""
Prompt模板测试
验证动态模板选择逻辑
"""

import sys
sys.path.insert(0, '/Users/sunhongliang/.openclaw/workspace/memory')

from rag_optimization_engine import RAGOptimizationEngine

def test_prompt_templates():
    """测试Prompt模板选择"""
    
    engine = RAGOptimizationEngine()
    
    test_cases = [
        ("analysis", 5, "high"),
        ("procedure", 3, "medium"),
        ("code", 0, "low"),
        ("memory", 8, "high"),
        ("general", 2, "medium"),
    ]
    
    print("="*60)
    print("Prompt模板选择测试")
    print("="*60)
    
    for intent, retrieved, quality in test_cases:
        config = engine.select_prompt_template(intent, retrieved, quality)
        
        print(f"\n意图: {intent}, 检索数: {retrieved}, 质量: {quality}")
        print(f"  选择模板: {config.get('template', 'unknown')}")
        print(f"  Chain of Thought: {config.get('chain_of_thought', False)}")
        print(f"  Multi-agent: {config.get('multi_agent', False)}")
        print(f"  Temperature: {config.get('temperature', 0.7)}")
    
    print("\n" + "="*60)
    print("可用模板:")
    templates = engine.prompt_config.get('dynamic_templates', {})
    for name, config in templates.items():
        print(f"  - {name}: {config.get('description', 'N/A')[:40]}...")
    print("="*60)

if __name__ == "__main__":
    test_prompt_templates()
