# Tavily Search

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ⏳ 等待安装 (ClawHub 速率限制) |
| 来源 | ClawHub |
| 版本 | v1.0.0 |
| 类型 | Web Search Skill |
| 位置 | `skills/tavily-search/` (待安装) |

## 核心功能

```json
[
  {
    "id": "tavily-func-001",
    "fact": "AI 搜索引擎 - Tavily 提供的高质量搜索结果",
    "category": "search",
    "timestamp": "2026-02-25",
    "status": "pending"
  },
  {
    "id": "tavily-func-002",
    "fact": "Web 搜索 - 实时互联网搜索",
    "category": "search",
    "timestamp": "2026-02-25",
    "status": "pending"
  },
  {
    "id": "tavily-func-003",
    "fact": "AI 原生 - 专为 AI Agent 优化的搜索结果",
    "category": "search",
    "timestamp": "2026-02-25",
    "status": "pending"
  }
]
```

## 安装状态

### 尝试过的方法
- ❌ `clawhub install tavily-search` - 速率限制
- ⏳ 已添加到自动重试脚本
- ⏳ 等待稍后重试

### 安装命令 (待执行)
```bash
clawhub install tavily-search --dir skills
```

## 与现有搜索工具对比

| 工具 | 类型 | 特点 |
|------|------|------|
| **Tavily Search** | Web API | AI 优化搜索 |
| QMD | 本地 | Markdown 文件搜索 |
| OpenClaw Memory | 本地 | 个人记忆搜索 |
| web_search | 外部 | Kimi 网络搜索 |

## 待办

- [ ] 等待 ClawHub 速率限制解除
- [ ] 完成 tavily-search 安装
- [ ] 配置 API Key
- [ ] 测试搜索功能
