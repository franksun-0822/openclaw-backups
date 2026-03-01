---
name: layered-architecture
description: >
  Implement 4-layer processing pipeline (Intent→Retrieval→Pattern→Generation).
  Use when: handling complex user requests, designing AI assistant architecture,
            optimizing response quality and structure.
  Requires: Python 3.10+, memory system configured
  Outputs: Structured response with quality assurance
---

# 分层处理架构 (Layered Processing Architecture)

## Quick Start

```python
from pipeline import LayeredProcessingPipeline

pipeline = LayeredProcessingPipeline()
response = pipeline.process("分析一下AI宠物市场")
```

## 4-Layer Pipeline

| Layer | Function | Output | Analogy |
|-------|----------|--------|---------|
| **L1 Intent** | 意图识别 | intent_type, entities, confidence | 边缘检测 |
| **L2 Retrieval** | 上下文检索 | memories, summary, gaps | 形状识别 |
| **L3 Pattern** | 模式选择 | mode, template, instructions | 部件识别 |
| **L4 Generation** | 生成输出 | content, quality_score, sources | 整体识别 |

## Intent Types

- `knowledge_query`: 事实查询 → 直接回答
- `analysis`: 分析评估 → 多维度表格
- `procedure`: 步骤流程 → 编号步骤
- `code`: 代码实现 → 代码+注释
- `memory_query`: 记忆检索 → 上下文优先
- `continuation`: 继续对话 → 快速响应
- `confirmation`: 确认收到 → 简洁回应
- `chitchat`: 闲聊问候 → 友好简短

## Configuration

Edit layer configs in `memory/config/`:
- `layer1_intent.yaml` - 意图识别规则
- `layer2_retrieval.yaml` - 检索策略
- `layer3_patterns.yaml` - 模式映射
- `layer4_templates/` - 输出模板

## Workflow

1. **Analyze**: 识别意图类型 + 提取实体
2. **Retrieve**: 关键词召回 → 语义重排序
3. **Select**: 根据意图+检索质量选择模式
4. **Generate**: 按模板生成 + 质量检查
5. **Validate**: 来源标注 + 约束检查
6. **Deliver**: 输出格式化 + 性能监控

## Performance Targets

- L1: <50ms
- L2: <200ms  
- L3: <20ms
- L4: <3000ms
- Total: <3.5s (P95 <5s)

For detailed implementation, see [REFERENCE.md](REFERENCE.md).
For code examples, see [EXAMPLES.md](EXAMPLES.md).
