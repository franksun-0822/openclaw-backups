---
name: optimization-engine
description: >
  Core optimization engine with dual routing, thinking chain, and parallel retrieval.
  Use when: routing queries, displaying thinking chains, optimizing performance.
  Requires: dual-router.yaml, thinking-chain.yaml, parallel-retrieval.yaml
  Outputs: Fast/slow channel decision, thinking chain display, retrieval strategy
---

# 优化引擎 (Optimization Engine)

## 核心能力

| 模块 | 功能 | 配置 |
|------|------|------|
| **双层路由** | 快速通道O(1)匹配 | `dual-router.yaml` |
| **思考链** | 自动分级显示 | `thinking-chain.yaml` |
| **并行检索** | 多策略并行 | `parallel-retrieval.yaml` |

## 快速使用

```python
from optimization_engine import OptimizationEngine, quick_route

# 方法1：快速路由检测
result = quick_route("继续")  # → Fast Channel

# 方法2：完整引擎
engine = OptimizationEngine()

# 路由决策
route = engine.fast_route(query)

# 思考链显示
if engine.should_show_thinking(query):
    thinking = engine.generate_thinking_chain(query, "analyze")

# 虚拟Agent分工
agents = engine.get_virtual_agents(query)
```

## 双层路由

### 快速通道 (80%命中率)

| 模式 | 关键词 | 动作 | 延迟 |
|------|--------|------|------|
| continuation | "继续""然后呢" | 延续上文 | <10ms |
| summarize | "总结""概括" | 结构化摘要 | <50ms |
| table_request | "表格""对比" | 强制表格 | <20ms |
| memory_query | "之前""还记得" | 记忆优先 | <30ms |

### 慢速通道 (复杂任务)

- 虚拟Agent分工
- 完整思考链
- 多工具协调

## 思考链分级

| 复杂度 | 触发条件 | 显示格式 | 示例 |
|--------|---------|---------|------|
| 简单 | 长度<20 | 跳过 | "好的" → 直接回答 |
| 中等 | 长度20-50 | 精简 | `[🔍→📚→✨]` |
| 复杂 | 长度>50 | 完整多行 | 分析/设计 → 5阶段 |

## 配置文件

```yaml
# memory/config/dual-router.yaml
fast_channel:
  patterns:
    continuation:
      keywords: ["继续", "然后呢", "接着说"]
      action: "fast_continuation"
      bypass_layers: ["thinking", "multi_agent"]
```

## 性能指标

- 路由检测：O(1)时间复杂度
- 思考链生成：<5ms
- 配置热加载：支持

For detailed implementation, see [REFERENCE.md](REFERENCE.md).
Run scripts: see [scripts/](scripts/)
