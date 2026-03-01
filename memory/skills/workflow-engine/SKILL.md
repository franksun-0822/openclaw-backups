---
name: workflow-engine
description: >
  Strict SOP workflow engine with checkpoints and fallback strategies.
  Use when: executing multi-step processes, ensuring quality, handling errors gracefully.
  Requires: Layered architecture configured
  Outputs: Executed workflow with validation at each step
---

# Workflow 引擎 (SOP化执行)

## 6步标准工作流

```yaml
workflow:
  1_analyze:
    name: "意图分析"
    action: "intent_recognition"
    timeout_ms: 50
    checks:
      - "confidence > 0.7"
      - "entities_extracted"
    fallback: "ask_clarification"
    
  2_retrieve:
    name: "上下文检索"
    action: "context_retrieval"
    timeout_ms: 200
    checks:
      - "top5_retrieved"
      - "gaps_identified"
    fallback: "broaden_search"
    
  3_select:
    name: "模式选择"
    action: "pattern_selection"
    timeout_ms: 20
    checks:
      - "mode_matched"
      - "template_loaded"
    fallback: "use_default_mode"
    
  4_generate:
    name: "内容生成"
    action: "response_generation"
    timeout_ms: 3000
    checks:
      - "quality_score > 0.6"
      - "sources_cited"
    fallback: "simplify_output"
    
  5_validate:
    name: "质量验证"
    action: "quality_check"
    timeout_ms: 100
    checks:
      - "format_compliant"
      - "constraints_met"
      - "safety_check_passed"
    fallback: "regenerate_with_constraints"
    
  6_deliver:
    name: "输出交付"
    action: "output_formatting"
    timeout_ms: 50
    checks:
      - "latency < 5000ms"
      - "metrics_logged"
    fallback: "deliver_raw_output"
```

## 检查点机制

### 自动检查类型

| 检查 | 说明 | 失败处理 |
|------|------|---------|
| **置信度检查** | confidence > threshold | fallback到询问澄清 |
| **超时检查** | execution_time < timeout | 跳过该层，使用默认值 |
| **完整性检查** | required_fields_present | 补充默认值或报错 |
| **质量检查** | quality_score > threshold | 重新生成或简化 |
| **安全检查** | 无敏感内容 | 拦截并提示 |

### 检查点代码示例

```python
def checkpoint(step_name: str, result: dict, rules: list) -> CheckpointResult:
    """执行检查点验证"""
    passed = True
    failed_rules = []
    
    for rule in rules:
        if not evaluate_rule(result, rule):
            passed = False
            failed_rules.append(rule)
    
    if not passed:
        fallback_action = get_fallback(step_name)
        return CheckpointResult(
            status="failed",
            failed_rules=failed_rules,
            fallback=fallback_action
        )
    
    return CheckpointResult(status="passed")
```

## Fallback策略

| 步骤 | 正常执行 | Fallback | Fallback效果 |
|------|---------|----------|-------------|
| L1意图 | 识别意图 | ask_clarification | 主动询问用户 |
| L2检索 | 召回记忆 | broaden_search | 扩大搜索范围 |
| L3模式 | 选择模板 | use_default_mode | 使用默认模板 |
| L4生成 | 完整生成 | simplify_output | 简化输出 |
| L5验证 | 通过检查 | regenerate | 重新生成 |
| L6交付 | 格式化 | deliver_raw | 原始输出 |

## 错误处理流程

```
执行步骤
    ↓
检查点验证
    ↓
  ┌─────────┐
  │ Passed? │
  └────┬────┘
   Yes │    │ No
      ↓    ↓
   继续  Fallback
           ↓
    执行备用策略
           ↓
    记录失败原因
           ↓
    通知用户（可选）
```

## 使用示例

```python
from workflow_engine import WorkflowEngine

engine = WorkflowEngine()
result = engine.execute(
    query="分析一下AI宠物市场",
    workflow="standard_6step",
    strict_mode=True  # 启用所有检查点
)

# 结果包含完整执行轨迹
print(result.trace)
# [✓] 1_analyze: 12ms, confidence=0.95
# [✓] 2_retrieve: 156ms, top5=5
# [✓] 3_select: 8ms, mode=analysis_v2
# [✓] 4_generate: 2345ms, quality=0.82
# [✓] 5_validate: 45ms, passed
# [✓] 6_deliver: 23ms, total=2589ms
```

## 性能监控

```python
# 每步性能指标
metrics = {
    "step_name": str,
    "execution_time_ms": int,
    "checkpoint_results": list,
    "fallback_triggered": bool,
    "output_quality": float
}

# 告警阈值
alerts = {
    "step_timeout": "execution_time > timeout * 1.5",
    "quality_drop": "quality_score < 0.5",
    "fallback_rate": "fallback_count / total > 0.1"
}
```

For detailed implementation, see [REFERENCE.md](REFERENCE.md).
