# Workflow Engine 详细文档

> 生产级SOP工作流引擎实现  
> 严格6步流程 + 检查点验证 + Fallback策略  
> 版本：v1.0  
> 设计：招财 🐾

---

## 架构设计

### 核心组件

```
WorkflowEngine
├── Step Handlers      # 步骤处理器注册表
├── Fallback Handlers  # Fallback处理器注册表
├── Checkpoint Engine  # 检查点验证引擎
└── Metrics Collector  # 性能指标收集器
```

### 执行流程

```
用户查询
    ↓
[1_analyze] 意图识别
    ↓ Checkpoint (confidence > 0.7?)
    ↓ Yes / No → Fallback: ask_clarification
    ↓
[2_retrieve] 上下文检索
    ↓ Checkpoint (top5 retrieved?)
    ↓ Yes / No → Fallback: broaden_search
    ↓
[3_select] 模式选择
    ↓ Checkpoint (mode matched?)
    ↓ Yes / No → Fallback: use_default_mode
    ↓
[4_generate] 内容生成
    ↓ Checkpoint (quality > 0.6?)
    ↓ Yes / No → Fallback: simplify_output
    ↓
[5_validate] 质量验证
    ↓ Checkpoint (all checks passed?)
    ↓ Yes / No → Fallback: regenerate
    ↓
[6_deliver] 输出交付
    ↓ Checkpoint (latency < 5s?)
    ↓ Yes / No → Fallback: deliver_raw
    ↓
最终结果 + 完整轨迹
```

---

## 6步工作流详解

### Step 1: 意图分析 (1_analyze)

**目标**：准确理解用户需求

**处理逻辑**：
- 提取意图类型（analysis/procedure/code/memory_query...）
- 提取关键实体
- 评估置信度

**检查点规则**：
```yaml
checks:
  - rule: "confidence > 0.7"      # 置信度必须>70%
    weight: 0.5                    # 权重50%
  - rule: "entities_extracted"     # 必须提取实体
    weight: 0.3
  - rule: "intent_type_valid"      # 意图类型必须有效
    weight: 0.2
```

**Fallback策略**：`ask_clarification`
```python
{
    "action": "ask_user",
    "message": "请详细说明您的需求",
    "suggestions": ["选项1", "选项2", "选项3"]
}
```

**失败场景示例**：
- 用户输入"那个东西" → 无实体 → fallback询问
- 输入太模糊 → 置信度0.3 → fallback询问

---

### Step 2: 上下文检索 (2_retrieve)

**目标**：获取相关记忆和背景

**处理逻辑**：
- 关键词召回Top20
- 语义重排序Top5
- 识别信息缺口

**检查点规则**：
```yaml
checks:
  - rule: "top5_retrieved"         # 必须召回5个结果
    weight: 0.4
  - rule: "retrieval_time < 200ms" # 检索必须<200ms
    weight: 0.3
  - rule: "gaps_identified"        # 必须识别信息缺口
    weight: 0.3
```

**Fallback策略**：`broaden_search`
```python
{
    "action": "search",
    "scope": "broad",              # 扩大搜索范围
    "synonyms": True,              # 启用同义词扩展
    "time_range": "all"            # 不限时间范围
}
```

**失败场景示例**：
- 新话题无记忆 → 召回0个 → fallback扩大搜索
- 检索超时300ms → fallback简化检索

---

### Step 3: 模式选择 (3_select)

**目标**：选择最佳处理策略

**处理逻辑**：
- 根据意图+检索质量选择模式
- 加载对应Prompt模板
- 设置特殊指令

**检查点规则**：
```yaml
checks:
  - rule: "mode_matched"           # 必须匹配到模式
    weight: 0.5
  - rule: "template_loaded"        # 模板必须加载成功
    weight: 0.5
```

**Fallback策略**：`use_default_mode`
```python
{
    "mode": "default",
    "template": "general_v1",
    "chain_of_thought": False       # 简化处理
}
```

**失败场景示例**：
- 未知意图类型 → 无法匹配 → fallback默认模式
- 模板文件缺失 → fallback通用模板

---

### Step 4: 内容生成 (4_generate)

**目标**：生成高质量回答

**处理逻辑**：
- 按模板生成结构化内容
- 质量评分
- 来源标注

**检查点规则**：
```yaml
checks:
  - rule: "quality_score > 0.6"    # 质量必须>60%
    weight: 0.4
  - rule: "sources_cited"          # 必须标注来源
    weight: 0.3
  - rule: "format_compliant"       # 必须符合格式
    weight: 0.3
```

**Fallback策略**：`simplify_output`
```python
{
    "simplified": True,
    "max_length": 500,             # 限制长度
    "format": "bullet_points",     # 简化格式
    "skip_details": True
}
```

**失败场景示例**：
- 生成内容空洞 → 质量0.4 → fallback简化输出
- 超时5s → fallback快速响应

---

### Step 5: 质量验证 (5_validate)

**目标**：确保输出符合标准

**处理逻辑**：
- 格式合规检查
- 约束满足检查
- 安全检查

**检查点规则**：
```yaml
checks:
  - rule: "format_compliant"       # 格式合规
    weight: 0.3
  - rule: "constraints_met"        # 满足约束
    weight: 0.4
  - rule: "safety_check_passed"    # 通过安全检查
    weight: 0.3
```

**Fallback策略**：`regenerate_with_constraints`
```python
{
    "regenerate": True,
    "strict": True,                # 严格模式
    "enforce_constraints": [
        "max_length: 1000",
        "must_include: ["结论", "建议"]"
    ]
}
```

**失败场景示例**：
- 未包含必需字段 → 验证失败 → fallback重新生成
- 安全检查触发 → fallback修改后重新生成

---

### Step 6: 输出交付 (6_deliver)

**目标**：格式化输出并记录指标

**处理逻辑**：
- 格式化为最终输出
- 记录性能指标
- 日志记录

**检查点规则**：
```yaml
checks:
  - rule: "latency < 5000ms"       # 总耗时<5s
    weight: 0.5
  - rule: "metrics_logged"         # 指标已记录
    weight: 0.5
```

**Fallback策略**：`deliver_raw_output`
```python
{
    "formatted": False,            # 原始输出
    "skip_metrics": False          # 但仍记录指标
}
```

---

## 检查点引擎

### 规则评估系统

支持以下规则类型：

| 规则类型 | 语法 | 示例 | 说明 |
|---------|------|------|------|
| 数值比较 | `field > value` | `confidence > 0.7` | 大于 |
| 数值比较 | `field < value` | `latency < 5000` | 小于 |
| 存在检查 | `field_exists` | `entities_extracted` | 字段存在且非空 |
| 长度检查 | `len(field) >= n` | `len(memories) >= 5` | 列表长度 |
| 包含检查 | `field contains value` | `content contains "结论"` | 字符串包含 |
| 正则匹配 | `field matches pattern` | `intent matches "^\w+$"` | 正则匹配 |

### 权重计算

```python
# 总权重 = 通过规则权重之和
total_weight = sum(check.weight for check in passed_checks)

# 通过阈值：总权重 >= 0.6 (60%)
is_passed = total_weight >= 0.6
```

**示例**：
```yaml
checks:
  - rule: "confidence > 0.7"      # weight: 0.5 (PASS)
  - rule: "entities_extracted"     # weight: 0.3 (PASS)  
  - rule: "intent_type_valid"      # weight: 0.2 (FAIL)

# 总权重 = 0.5 + 0.3 = 0.8 >= 0.6 → PASSED
```

---

## Fallback策略库

### 完整Fallback清单

| Fallback | 触发场景 | 行为 | 结果 |
|---------|---------|------|------|
| **ask_clarification** | 意图不明 | 主动询问用户 | 多轮交互 |
| **broaden_search** | 检索不到 | 扩大搜索范围 | 可能相关 |
| **use_default_mode** | 无匹配模式 | 使用默认模板 | 通用输出 |
| **simplify_output** | 生成质量低 | 简化内容和格式 | 快速响应 |
| **regenerate** | 验证失败 | 重新生成 | 质量提升 |
| **deliver_raw** | 超时 | 原始输出 | 不丢数据 |
| **skip_step** | 严重超时 | 跳过该层 | 降质服务 |
| **error_response** | 严重错误 | 返回错误提示 | 安全降级 |

### Fallback链

```python
# 如果fallback也失败，尝试下一个
def execute_with_fallback_chain(step, data):
    fallbacks = [
        step.primary_fallback,
        step.secondary_fallback,
        "error_response"
    ]
    
    for fallback in fallbacks:
        result = execute_fallback(fallback, data)
        if result.success:
            return result
    
    return error_response()
```

---

## 性能监控

### 指标收集

```python
metrics = {
    "timestamp": "2026-02-27T17:30:00",
    "query_hash": "abc123",
    "total_time_ms": 3200,
    "fallback_count": 1,
    "fallback_rate": 0.17,
    
    "step_metrics": [
        {"step": "1_analyze", "time_ms": 45, "status": "passed"},
        {"step": "2_retrieve", "time_ms": 180, "status": "passed"},
        {"step": "3_select", "time_ms": 15, "status": "passed"},
        {"step": "4_generate", "time_ms": 2800, "status": "fallback"},
        {"step": "5_validate", "time_ms": 80, "status": "passed"},
        {"step": "6_deliver", "time_ms": 80, "status": "passed"}
    ]
}
```

### 告警规则

```yaml
alerts:
  - name: "high_latency"
    condition: "total_time_ms > 5000"
    severity: "warning"
    action: "log_and_notify"
    
  - name: "high_fallback_rate"
    condition: "fallback_rate > 0.3"
    severity: "critical"
    action: "alert_admin"
    
  - name: "step_timeout"
    condition: "step_time > step_timeout * 1.5"
    severity: "warning"
    action: "log"
    
  - name: "quality_drop"
    condition: "quality_score < 0.4"
    severity: "critical"
    action: "alert_and_review"
```

---

## 使用示例

### 基础使用

```python
from workflow_engine import WorkflowEngine

engine = WorkflowEngine()

# 注册处理器
engine.register_step_handler("intent_recognition", intent_handler)
engine.register_step_handler("context_retrieval", retrieval_handler)
engine.register_step_handler("pattern_selection", pattern_handler)
engine.register_step_handler("response_generation", generation_handler)
engine.register_step_handler("quality_check", quality_handler)
engine.register_step_handler("output_formatting", format_handler)

# 执行
result = engine.execute("分析一下AI宠物市场", strict_mode=True)

# 查看轨迹
print(engine.format_trace(result))
```

### 输出示例

```markdown
## Workflow执行轨迹

✅ **1. 意图分析** (45ms)
   - intent: analysis
   - confidence: 0.92
   - entities: ["AI宠物", "市场"]

✅ **2. 上下文检索** (180ms)
   - retrieved: 5 memories
   - top_score: 0.85

✅ **3. 模式选择** (15ms)
   - mode: deep_analysis
   - template: analysis_v2

⚠️ **4. 内容生成** (2800ms)
   - 检查失败: quality_score > 0.6
   - → Fallback: simplify_output
   - 简化后质量: 0.72

✅ **5. 质量验证** (80ms)
   - format: passed
   - constraints: passed

✅ **6. 输出交付** (80ms)
   - latency: 3200ms

**总计**: 3200ms | Fallback: 1次
```

---

## 集成指南

### 与分层架构集成

```python
# 将分层架构的各层注册为workflow步骤
engine.register_step_handler("intent_recognition", layer1_intent_recognizer)
engine.register_step_handler("context_retrieval", layer2_context_retriever)
engine.register_step_handler("pattern_selection", layer3_pattern_selector)
engine.register_step_handler("response_generation", layer4_response_generator)
```

### 与反馈学习集成

```python
# 在workflow完成后，收集反馈用于学习
if result.success:
    feedback_collector.record(result)
    
    if user_provides_feedback:
        learning_engine.learn_from_feedback(feedback)
```

---

## 配置参考

### 完整配置示例

```yaml
# workflow_config.yaml

workflow:
  name: "standard_6step"
  version: "1.0"
  
  steps:
    1_analyze:
      timeout_ms: 50
      strict_mode: true
      checks:
        - rule: "confidence > 0.7"
          weight: 0.5
        - rule: "entities_extracted"
          weight: 0.3
        - rule: "intent_type_valid"
          weight: 0.2
      fallback: "ask_clarification"
      
    2_retrieve:
      timeout_ms: 200
      strict_mode: true
      checks:
        - rule: "top5_retrieved"
          weight: 0.4
        - rule: "retrieval_time < 200ms"
          weight: 0.3
        - rule: "gaps_identified"
          weight: 0.3
      fallback: "broaden_search"
      
    # ... 其他步骤

  fallback_handlers:
    ask_clarification:
      type: "interactive"
      max_retries: 3
      
    simplify_output:
      type: "transform"
      max_length: 500
      format: "bullet_points"

  monitoring:
    enabled: true
    log_level: "INFO"
    alert_on_fallback_rate: 0.3
    alert_on_latency_ms: 5000
```

---

## 测试策略

### 单元测试

```python
def test_checkpoint_evaluation():
    engine = WorkflowEngine()
    
    data = {"confidence": 0.8, "entities": ["A", "B"]}
    checks = [
        {"rule": "confidence > 0.7", "weight": 0.5},
        {"rule": "entities_extracted", "weight": 0.5}
    ]
    
    result = engine._run_checkpoints(data, checks, None)
    assert result.status == StepStatus.PASSED

def test_fallback_execution():
    engine = WorkflowEngine()
    
    result = engine._execute_fallback("simplify_output", {})
    assert result["simplified"] == True
```

### 集成测试

```python
def test_full_workflow():
    engine = create_test_engine()
    
    result = engine.execute("测试查询", strict_mode=True)
    
    assert result.success
    assert len(result.trace) == 6
    assert result.total_time_ms < 5000
```

---

**Workflow Engine v1.0 文档完成** 🐾

实现了：
- ✅ 严格6步SOP工作流
- ✅ 检查点验证机制
- ✅ Fallback策略链
- ✅ 性能监控
- ✅ 完整使用文档
