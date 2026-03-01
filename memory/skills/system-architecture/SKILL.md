---
name: system-architecture
description: >
  Complete v5.0 layered intelligent system with dual-loop architecture.
  Use when: designing AI assistant architecture, implementing production systems,
            understanding分层处理+反馈学习联动机制.
  Requires: Layered architecture, feedback learning, A/B testing
  Outputs: Production-ready system design with continuous improvement
---

# 招财分层智能系统 v5.0

## 双循环架构

```
┌─────────────────────────────────────┐
│           主循环：请求处理           │
│   输入 → L1 → L2 → L3 → L4 → 输出   │
│                ↓                    │
│           反馈收集器                 │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│          副循环：持续学习            │
│   错误归因 → 学习引擎 → A/B → 固化  │
└─────────────────────────────────────┘
```

## 4层处理流水线

| Layer | Function | Latency | Output |
|-------|----------|---------|--------|
| **L1 Intent** | 意图识别+实体提取 | <50ms | IntentResult |
| **L2 Retrieval** | 关键词召回+语义重排 | <200ms | RetrievalResult |
| **L3 Pattern** | 模式选择+模板加载 | <20ms | PatternConfig |
| **L4 Generation** | 结构化生成+质检 | <3s | FinalResponse |

## 反馈学习闭环

1. **收集反馈** - 显式（点赞/纠正）+ 隐式（行为信号）
2. **错误归因** - 判断L1/L2/L3/L4哪层出错
3. **生成调整** - 针对性优化（如扩展同义词）
4. **A/B测试** - 验证调整效果（需>10%提升）
5. **配置固化** - 有效调整写入配置文件

## Key Metrics

| Metric | Target | Current |
|--------|--------|---------|
| L1 Accuracy | >90% | 75% → 90% |
| L2 Hit Rate | >80% | 60% → 85% |
| User Satisfaction | >4.2/5 | 3.5 → 4.2 |
| Learning Effectiveness | >60% | - |
| Avg Latency | <2s | 2.5s → 1.8s |

## 8周实施路线

| Phase | Week | Focus |
|-------|------|-------|
| 基础 | 1-2 | 4层模块实现 |
| 反馈 | 3-4 | 反馈收集+学习闭环 |
| 测试 | 5-6 | 联动测试+优化 |
| 部署 | 7-8 | 监控+灰度+全量 |

For complete architecture, see [REFERENCE.md](REFERENCE.md).
