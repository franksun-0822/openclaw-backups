# 知识图谱 Schema v3.0 - 三元组结构化规范

基于 Graph-Memory 理念的改进版 Schema，实现精准去噪、跨对话复用、知识蒸馏。

---

## 📐 核心三元组模型

```
[实体] --[关系]--> [实体/值]
   ↓        ↓           ↓
Subject  Predicate    Object
```

### 支持的实体类型 (Entity Types)

| 类型 | 代码 | 说明 | 示例 |
|------|------|------|------|
| **TASK** | T | 任务/待办事项 | "完成周报", "学习Python" |
| **SKILL** | S | 技能/能力/知识 | "流程设计", "Python编程" |
| **EVENT** | E | 事件/发生的事实 | "完成培训", "发布文章" |
| **ENTITY** | N | 命名实体/对象 | "OpenClaw", "孙总", "MacBook" |
| **CONCEPT** | C | 抽象概念 | "复利智能", "上下文膨胀" |
| **DECISION** | D | 决策/结论 | "选择本地部署方案" |

### 支持的关系类型 (Relation Types)

| 关系 | 代码 | 说明 | 示例 |
|------|------|------|------|
| **HAS** | has | 拥有/具备 | "孙总 HAS 技能:Python" |
| **NEEDS** | needs | 需要 | "TASK:周报 NEEDS 工具:Excel" |
| **LEADS_TO** | leads_to | 导致/引向 | "学习Python LEADS_TO 技能提升" |
| **PART_OF** | part_of | 属于/部分 | "概念:去噪 PART_OF 系统:记忆优化" |
| **DEPENDS_ON** | depends_on | 依赖 | "功能A DEPENDS_ON API_KEY" |
| **SIMILAR_TO** | similar_to | 相似 | "方法A SIMILAR_TO 方法B" |
| **SUPERSEDES** | supersedes | 替代/取代 | "Schema v3.0 SUPERSEDES v2.0" |
| **RELATED_TO** | related_to | 相关 | "AI编程 RELATED_TO 大模型" |

---

## 📝 items.json 新 Schema

```json
{
  "schema_version": "3.0",
  "schema_name": "graph-memory-triple",
  "last_distilled": "2026-03-24T21:00:00+08:00",
  "distillation_stats": {
    "total_facts": 0,
    "active_facts": 0,
    "superseded_facts": 0,
    "compression_ratio": 0.0
  },
  "items": [
    {
      "id": "unique-id",
      "triple": {
        "subject": {
          "type": "TASK|SKILL|EVENT|ENTITY|CONCEPT|DECISION",
          "name": "实体名称",
          "id": "可选的实体ID"
        },
        "predicate": {
          "type": "has|needs|leads_to|part_of|depends_on|similar_to|supersedes|related_to",
          "confidence": 0.95
        },
        "object": {
          "type": "TASK|SKILL|EVENT|ENTITY|CONCEPT|DECISION|VALUE",
          "name": "目标实体或值",
          "value": "如果是原始值"
        }
      },
      "content": {
        "statement": "人类可读的陈述句",
        "context": "产生这个事实的上下文摘要",
        "source": {
          "type": "conversation|document|web|observation",
          "reference": "会话ID或文档路径"
        }
      },
      "metadata": {
        "created_at": "2026-03-24T21:00:00+08:00",
        "updated_at": "2026-03-24T21:00:00+08:00",
        "session_id": "创建时的会话ID",
        "access_count": 0,
        "last_accessed": null
      },
      "lifecycle": {
        "status": "active|stale|superseded|archived",
        "superseded_by": "新事实的ID",
        "valid_from": "2026-03-24",
        "valid_until": null,
        "ttl_days": 365
      },
      "distillation": {
        "original_tokens": 150,
        "distilled_tokens": 45,
        "compression_ratio": 0.70,
        "extracted_from": ["原始内容ID1", "原始内容ID2"],
        "merge_count": 0
      },
      "tags": ["标签1", "标签2"],
      "priority": 1
    }
  ],
  "entity_index": {
    "ENTITY:OpenClaw": ["fact-id-1", "fact-id-2"],
    "SKILL:流程设计": ["fact-id-3"]
  },
  "relation_graph": {
    "nodes": [],
    "edges": []
  }
}
```

---

## 🧠 知识蒸馏流程

### Step 1: 原始内容捕获
- 从对话、文档、网页提取原始信息
- 记录完整上下文

### Step 2: 实体识别与提取
```
原始文本: "孙总决定采用本地部署方案，因为关注隐私和成本"
提取:
- 实体: 孙总 (ENTITY)
- 实体: 本地部署 (CONCEPT)
- 实体: 隐私 (CONCEPT)
- 实体: 成本 (CONCEPT)
```

### Step 3: 三元组构建
```json
{
  "subject": {"type": "DECISION", "name": "采用本地部署方案"},
  "predicate": {"type": "made_by", "confidence": 1.0},
  "object": {"type": "ENTITY", "name": "孙总"}
}
{
  "subject": {"type": "DECISION", "name": "采用本地部署方案"},
  "predicate": {"type": "depends_on", "confidence": 0.9},
  "object": {"type": "CONCEPT", "name": "隐私"}
}
{
  "subject": {"type": "DECISION", "name": "采用本地部署方案"},
  "predicate": {"type": "depends_on", "confidence": 0.9},
  "object": {"type": "CONCEPT", "name": "成本"}
}
```

### Step 4: 去重与合并
- 使用 Jaccard 相似度检测重复
- 合并相似度 > 0.85 的事实
- 保留最新版本，标记 superseded

### Step 5: 索引更新
- 更新 entity_index 倒排索引
- 更新 relation_graph 图结构
- 计算压缩比率

---

## 📊 Token 优化计算

| 阶段 | Token 估算 | 优化策略 |
|------|-----------|----------|
| 原始对话 | 500-2000 | 完整存储在 daily notes |
| 蒸馏提取 | 100-300 | 提取关键三元组 |
| 图谱存储 | 50-100 | 结构化存储到 items.json |
| 检索加载 | 20-50 | 按需加载相关实体 |
| **总体压缩** | **75-90%** | 分层存储策略 |

---

## 🔄 迁移计划

### Phase 1: Schema 定义 (当前)
- ✅ 定义 v3.0 Schema
- ✅ 创建迁移脚本

### Phase 2: 存量迁移
- 读取现有 items.json
- 自动转换为三元组格式
- 标记 distillation 信息

### Phase 3: 新数据采用
- 新捕获的事实使用 v3.0 格式
- 旧数据逐步迁移

### Phase 4: 检索优化
- 实现基于 entity_index 的快速检索
- 支持关系图谱查询

---

## 📁 文件结构

```
memory/areas/topics/<topic>/
├── summary.md          # 主题总结（人类可读）
├── items.json          # 原子事实（v3.0 三元组格式）
├── entity_graph.json   # 实体关系图（自动生成）
└── raw/                # 原始内容归档（可选）
    ├── 2026-03-24-conversation-1.md
    └── 2026-03-24-document-1.md
```

---

_Last updated: 2026-03-24_
_Schema Version: 3.0_
