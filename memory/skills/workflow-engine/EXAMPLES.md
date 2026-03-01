# Workflow Engine - 实战示例

## 示例1：标准请求处理

### 场景
用户询问："分析一下AI宠物市场的前景"

### 完整执行轨迹

```python
from workflow_engine import WorkflowEngine

engine = WorkflowEngine()

# 注册处理器（简化示例）
def mock_intent_recognition(data):
    return {
        "intent_type": "analysis",
        "confidence": 0.92,
        "entities": ["AI宠物", "市场", "前景"],
        "urgency": "normal"
    }

def mock_context_retrieval(data):
    return {
        "memories": [
            {"content": "抖音AI宠物调研...", "relevance": 0.88},
            {"content": "宠物健康监测方案...", "relevance": 0.85},
            {"content": "市场趋势分析...", "relevance": 0.82},
            {"content": "竞品分析报告...", "relevance": 0.78},
            {"content": "用户调研数据...", "relevance": 0.75}
        ],
        "gaps": ["最新2025年数据"]
    }

def mock_pattern_selection(data):
    return {
        "mode": "deep_analysis",
        "template": "analysis_v2",
        "instructions": ["必须包含具体数字", "对比至少2个平台"]
    }

def mock_response_generation(data):
    return {
        "content": "## 核心结论\nAI宠物市场...",
        "quality_score": 0.82,
        "sources": ["file1.md", "file2.md"]
    }

def mock_quality_check(data):
    return {"passed": True, "checks": ["format", "constraints", "safety"]}

def mock_output_formatting(data):
    return {"final_output": data.get("content", ""), "formatted": True}

# 注册
engine.register_step_handler("intent_recognition", mock_intent_recognition)
engine.register_step_handler("context_retrieval", mock_context_retrieval)
engine.register_step_handler("pattern_selection", mock_pattern_selection)
engine.register_step_handler("response_generation", mock_response_generation)
engine.register_step_handler("quality_check", mock_quality_check)
engine.register_step_handler("output_formatting", mock_output_formatting)

# 执行
result = engine.execute("分析一下AI宠物市场的前景", strict_mode=True)

# 输出轨迹
print(engine.format_trace(result))
```

### 输出

```markdown
## Workflow执行轨迹

✅ **1. 意图分析** (12ms)
   - intent: analysis
   - confidence: 0.92
   - entities: ["AI宠物", "市场", "前景"]

✅ **2. 上下文检索** (156ms)
   - retrieved: 5 memories
   - top_relevance: 0.88
   - gaps: ["最新2025年数据"]

✅ **3. 模式选择** (8ms)
   - mode: deep_analysis
   - template: analysis_v2
   - instructions: 2 items

✅ **4. 内容生成** (2345ms)
   - quality_score: 0.82
   - sources: 2 cited

✅ **5. 质量验证** (45ms)
   - format: passed
   - constraints: passed
   - safety: passed

✅ **6. 输出交付** (23ms)
   - latency: 2589ms
   - metrics: logged

**总计**: 2589ms | Fallback: 0次 | 状态: 成功
```

---

## 示例2：Fallback触发场景

### 场景
用户输入太模糊："那个东西"

### 执行轨迹

```markdown
⚠️ **1. 意图分析** (15ms)
   - confidence: 0.35
   - 检查失败: confidence > 0.7
   - → Fallback: ask_clarification

   系统响应：
   "请详细说明您的需求。您是指：
   1. AI宠物项目
   2. 本地部署方案
   3. 优化升级项目"

⏳ **2-6. 后续步骤** (跳过)
   - 等待用户澄清...
```

### 用户澄清后继续

```markdown
✅ **1. 意图分析** (10ms) [重试]
   - intent: memory_query
   - confidence: 0.88
   - entity: "AI宠物项目"

✅ **2. 上下文检索** (120ms)
   - retrieved: 5 memories about AI宠物
   ...

**总计**: 1890ms | Fallback: 1次 | 最终成功
```

---

## 示例3：检索质量Fallback

### 场景
查询新话题，无相关记忆

```markdown
✅ **1. 意图分析** (20ms)
   - intent: knowledge_query
   - confidence: 0.85

⚠️ **2. 上下文检索** (50ms)
   - retrieved: 0 memories
   - 检查失败: top5_retrieved
   - → Fallback: broaden_search

   扩大搜索：
   - 启用同义词扩展
   - 扩大时间范围
   - 降低相关性阈值

   新结果：
   - retrieved: 3 memories (相关性较低)

✅ **3. 模式选择** (12ms)
   - mode: general_query (自适应调整)

⚠️ **4. 内容生成** (3100ms)
   - quality_score: 0.52
   - 检查失败: quality_score > 0.6
   - → Fallback: simplify_output

   简化后：
   - quality_score: 0.71
   - format: bullet_points
   - length: 380 chars

✅ **5-6. 验证与交付** (60ms)

**总计**: 3242ms | Fallback: 2次 | 状态: 成功(降级)
```

---

## 示例4：超时Fallback链

### 场景
复杂分析导致L4超时

```markdown
✅ **1. 意图分析** (18ms)
✅ **2. 上下文检索** (180ms)
✅ **3. 模式选择** (15ms)

⚠️ **4. 内容生成** (4500ms)
   - 超时: > 3000ms
   - → Primary Fallback: simplify_output
   - 仍超时: 1200ms
   - → Secondary Fallback: skip_step

⏳ **5. 质量验证** (30ms) [简化检查]
   - 跳过详细验证
   
✅ **6. 输出交付** (20ms)

**总计**: 4763ms | Fallback: 2次 | 状态: 成功(降质)

注意：虽然完成，但输出质量较低，建议后续优化
```

---

## 示例5：批量处理统计

```python
# 批量测试100个查询
test_queries = [
    "分析一下AI宠物市场",
    "之前的项目怎么样了",
    "继续",
    "什么是RAG",
    "写个Python函数",
    # ... 100个查询
]

results = []
for query in test_queries:
    result = engine.execute(query, strict_mode=True)
    results.append(result)

# 统计分析
stats = {
    "total_queries": len(results),
    "success_rate": sum(1 for r in results if r.success) / len(results),
    "avg_latency_ms": sum(r.total_time_ms for r in results) / len(results),
    "fallback_rate": sum(r.fallback_count for r in results) / len(results),
    "p95_latency_ms": sorted([r.total_time_ms for r in results])[int(len(results)*0.95)]
}

print(f"""
批量处理统计:
- 总查询数: {stats['total_queries']}
- 成功率: {stats['success_rate']:.1%}
- 平均延迟: {stats['avg_latency_ms']:.0f}ms
- Fallback率: {stats['fallback_rate']:.2f}次/查询
- P95延迟: {stats['p95_latency_ms']}ms
""")
```

### 输出

```
批量处理统计:
- 总查询数: 100
- 成功率: 97.0%
- 平均延迟: 1850ms
- Fallback率: 0.23次/查询
- P95延迟: 4200ms

质量分析:
- 无Fallback: 77次 (77%)
- 1次Fallback: 18次 (18%)
- 2次+Fallback: 2次 (2%)
- 失败: 3次 (3%)
```

---

## 示例6：与反馈学习联动

```python
from workflow_engine import WorkflowEngine
from feedback_learning import LearningEngine

engine = WorkflowEngine()
learning = LearningEngine()

# 执行并收集反馈
result = engine.execute("分析一下市场")

# 用户反馈
user_feedback = {
    "rating": 3,  # 1-5分
    "reason": "不够具体",
    "expected": "应该对比抖音和小红书"
}

# 记录完整上下文
feedback_record = {
    "query": "分析一下市场",
    "workflow_result": result,
    "layer_outputs": {
        "layer1": result.trace[0].output_data,
        "layer2": result.trace[1].output_data,
        "layer3": result.trace[2].output_data,
        "layer4": result.trace[3].output_data,
    },
    "user_feedback": user_feedback
}

# 触发学习
learning.learn_from_feedback(feedback_record)

# 分析结果：可能是L2检索不全面
# 自动调整：扩展同义词（"市场"→"平台、渠道"）
```

---

## 性能调优示例

### 调整超时阈值

```python
# 默认配置
engine = WorkflowEngine()

# 严格模式（高质量，可能慢）
strict_engine = WorkflowEngine()
strict_engine.STANDARD_WORKFLOW["4_generate"]["timeout_ms"] = 5000
strict_engine.STANDARD_WORKFLOW["4_generate"]["checks"][0]["rule"] = "quality_score > 0.8"

# 快速模式（快速响应，可能质量低）
fast_engine = WorkflowEngine()
fast_engine.STANDARD_WORKFLOW["4_generate"]["timeout_ms"] = 1500
fast_engine.STANDARD_WORKFLOW["4_generate"]["checks"][0]["rule"] = "quality_score > 0.5"

# 使用场景
if urgency == "high":
    result = fast_engine.execute(query)
else:
    result = strict_engine.execute(query)
```

---

**Workflow Engine 实战示例完成** 🐾
