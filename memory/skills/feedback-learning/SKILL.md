---
name: feedback-learning
description: >
  Implement feedback-driven continuous learning system.
  Use when: user is dissatisfied with response, need to improve accuracy,
            optimizing specific layer performance (L1/L2/L3/L4).
  Requires: feedback database, A/B testing framework
  Outputs: layer-specific adjustments, config updates
---

# 反馈学习机制 (Feedback Learning)

## Quick Start

```python
from learning_engine import LearningEngine

engine = LearningEngine()
engine.learn_from_feedback(feedback_record)
# Auto-generates adjustment → A/B test → deploy if effective
```

## Core Loop

```
User Feedback → Error Analysis → Adjustment → A/B Test → Deploy
      ↑________________________________________________↓
```

## Feedback Types

| Type | Signal | Action |
|------|--------|--------|
| **thumbs_up** | 满意 | Record success pattern |
| **thumbs_down** | 不满意 | Trigger error analysis |
| **correction** | "应该是..." | Learn expected output |
| **rating** | 1-5分 | Quantify satisfaction |

## Error Attribution

| Error Pattern | Layer | Adjustment |
|--------------|-------|------------|
| Wrong intent | L1 | Add intent patterns |
| Irrelevant retrieval | L2 | Expand synonyms |
| Wrong format | L3 | Adjust mode mapping |
| Poor quality | L4 | Enhance prompts |
| Hallucination | L4 | Strengthen source rules |

## A/B Testing

```python
# Create test
test_id = ab_tester.create_test(adjustment, test_size=100)

# Assign users
group = ab_tester.assign_group(test_id, user_id)  # A or B

# Auto-deploy if improvement > 10%
```

## Learning Log

```yaml
learning_record:
  - id: "learn_001"
    feedback: "fb_001"
    error_layer: "layer2"
    adjustment: "expand_synonyms"
    ab_result: {improvement: "+26%", decision: "adopt"}
    deployed_at: "2026-02-27T15:00:00"
```

## Key Principles

1. **分层归因** - 精准定位问题层
2. **小步快跑** - 小调整+A/B验证
3. **数据驱动** - 用满意度量化效果
4. **持续积累** - 固化为长期配置

For detailed implementation, see [REFERENCE.md](REFERENCE.md).
For configuration, see [learning_config.yaml](learning_config.yaml).
