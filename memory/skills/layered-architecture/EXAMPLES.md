# 分层处理架构 - 实战示例

## 示例1：分析类请求处理

### 输入
```
"分析一下AI宠物市场的前景"
```

### L1 意图识别输出
```json
{
  "intent_type": "analysis",
  "confidence": 0.95,
  "entities": ["AI宠物", "市场", "前景"],
  "urgency": "normal",
  "format_hint": "table"
}
```

### L2 检索输出
```json
{
  "retrieved_memories": [
    {"content": "AI宠物抖音调研...", "relevance": 0.92},
    {"content": "宠物健康监测方案...", "relevance": 0.85}
  ],
  "context_summary": "用户关注AI宠物创业，有抖音调研基础",
  "gaps": ["最新市场数据"]
}
```

### L3 模式选择
```json
{
  "processing_mode": "deep_analysis",
  "prompt_template": "analysis_v2",
  "special_instructions": [
    "必须包含具体数字",
    "对比至少2个平台",
    "给出行动建议"
  ]
}
```

### L4 生成输出
```markdown
## 核心结论
AI宠物市场处于早期阶段，抖音内容赛道机会最大

## 详细分析
| 维度 | 分析 | 评估 |
|------|------|------|
| 市场规模 | 2025年预计50亿 | 高增长 |
| 竞争强度 | 抖音头部账号<100个 | 低竞争 |

## 行动建议
1. 立即：注册抖音账号，发布AI宠物视频
2. 短期：建立内容矩阵，测试不同形式
3. 长期：开发AI宠物健康监测产品
```

## 示例2：记忆查询处理

### 输入
```
"之前的项目怎么样了"
```

### L1 输出
```json
{
  "intent_type": "memory_query",
  "confidence": 0.88,
  "entities": ["项目"],
  "ambiguity": true
}
```

### 歧义处理
当"项目"匹配多个记忆时：
```json
{
  "action": "ask_for_clarification",
  "options": [
    "AI宠物项目（最近讨论）",
    "本地部署方案（上周讨论）",
    "优化升级项目（上月讨论）"
  ]
}
```

## 示例3：快速响应（Continuation）

### 输入
```
"继续"
```

### L1 输出
```json
{
  "intent_type": "continuation",
  "confidence": 0.99
}
```

### 快速通道
跳过L2检索，直接延续上文：
- 响应时间：<500ms
- 复用之前的context
- 保持话题连贯性

## 示例4：代码生成

### 输入
```
"写一个Python函数，实现两阶段检索"
```

### L3 模式选择
```json
{
  "processing_mode": "code_generation",
  "prompt_template": "code_v2",
  "special_instructions": [
    "包含详细注释",
    "添加类型提示",
    "包含单元测试"
  ]
}
```

### L4 输出结构
```python
def two_stage_retrieval(
    query: str,
    top_k_keyword: int = 20,
    top_k_semantic: int = 5
) -> List[RetrievalResult]:
    """
    两阶段检索：关键词召回 + 语义重排序
    
    Args:
        query: 用户查询
        top_k_keyword: 第一阶段召回数量
        top_k_semantic: 第二阶段返回数量
    
    Returns:
        排序后的检索结果列表
    """
    # Phase 1: Keyword retrieval
    candidates = keyword_index.search(query, top_k_keyword)
    
    # Phase 2: Semantic reranking
    results = semantic_rerank(query, candidates, top_k_semantic)
    
    return results
```

## 性能对比

| 请求类型 | 传统方式 | 分层架构 | 提升 |
|---------|---------|---------|------|
| 继续/好的 | 2.5s | 0.3s | 8x |
| 记忆查询 | 3.2s | 1.8s | 1.8x |
| 深度分析 | 5.1s | 3.2s | 1.6x |
| 代码生成 | 4.5s | 3.5s | 1.3x |
