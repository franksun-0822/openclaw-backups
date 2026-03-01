#!/usr/bin/env python3
"""
智能切分测试
验证语义切分的质量和上下文完整性
"""

import sys
sys.path.insert(0, '/Users/sunhongliang/.openclaw/workspace/memory')

from rag_optimization_engine import RAGOptimizationEngine

def test_smart_chunking():
    """测试智能切分"""
    
    # 测试文本
    test_content = """
# AI宠物项目

## 项目背景
AI宠物赛道正处于早期阶段，市场潜力巨大。

## 技术选型
决定采用本地部署方案，使用Ollama+LangChain。

### 原因分析
- 隐私保护：数据不出本地
- 成本控制：无需API费用
- 灵活性：可自定义模型

## 实施计划
第一阶段完成MVP，第二阶段推广。
"""
    
    engine = RAGOptimizationEngine()
    
    print("="*60)
    print("智能切分测试")
    print("="*60)
    
    chunks = engine.smart_chunk(
        text=test_content,
        source_file="test.md",
        topic="AI宠物项目"
    )
    
    print(f"\n生成 {len(chunks)} 个chunks:\n")
    
    for i, chunk in enumerate(chunks, 1):
        print(f"Chunk {i}:")
        print(f"  类型: {chunk.get('chunk_type', 'unknown')}")
        print(f"  上下文路径: {chunk.get('context_path', 'N/A')}")
        print(f"  内容预览: {chunk.get('content', '')[:60]}...")
        print()
    
    # 验证上下文完整性
    print("="*60)
    print("验证:")
    
    context_paths = [c.get('context_path', '') for c in chunks]
    print(f"  ✅ 所有chunks都有context_path: {all(context_paths)}")
    
    has_metadata = all('metadata' in c for c in chunks)
    print(f"  ✅ 所有chunks都有metadata: {has_metadata}")
    
    print("="*60)

if __name__ == "__main__":
    test_smart_chunking()
