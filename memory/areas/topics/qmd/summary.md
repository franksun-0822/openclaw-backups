# QMD - Quick Markdown Search

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ✅ 已安装 |
| 来源 | npm (@tobilu/qmd) |
| 版本 | v1.0.7 |
| 作者 | tobilu |
| 技术栈 | Node.js + SQLite + Vector DB |
| 位置 | `~/.npm-global/bin/qmd` |

## 核心功能

```json
[
  {
    "id": "qmd-func-001",
    "fact": "混合搜索 - BM25 + 向量搜索 + LLM 重排序",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "qmd-func-002",
    "fact": "集合管理 - 创建/索引/删除文档集合",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "qmd-func-003",
    "fact": "MCP 服务器 - Model Context Protocol 支持",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "qmd-func-004",
    "fact": "多种搜索模式 - query/search/vsearch",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "qmd-func-005",
    "fact": "向量嵌入 - 900 tokens/块, 15% 重叠",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  }
]
```

## 安装

```bash
npm install -g @tobilu/qmd
```

## 核心命令

### 集合管理
```bash
qmd collection add [path] --name <name> --mask <pattern>  # 创建/索引集合
qmd collection list                                       # 列出集合
qmd collection remove <name>                              # 删除集合
qmd collection rename <old> <new>                         # 重命名
```

### 搜索命令
```bash
qmd query <query>       # 混合搜索 (推荐)
qmd search <query>      # 全文搜索 (BM25)
qmd vsearch <query>     # 向量搜索
```

### MCP 服务器
```bash
qmd mcp                       # 启动 MCP (stdio)
qmd mcp --http [--port 8181]  # 启动 MCP (HTTP)
qmd mcp --http --daemon       # 后台守护进程
qmd mcp stop                  # 停止守护进程
```

### 其他命令
```bash
qmd status              # 索引状态
qmd update [--pull]     # 重新索引
qmd embed [-f]          # 创建向量嵌入
qmd cleanup             # 清理缓存
```

## 使用示例

### 1. 创建集合并索引
```bash
# 索引 memory 目录下的所有 markdown 文件
qmd collection add ./memory --name my-memory --mask "**/*.md"
```

### 2. 搜索
```bash
# 混合搜索 (BM25 + 向量 + 重排序)
qmd query "AI编程技巧"

# 全文搜索
qmd search "记忆系统"

# 向量搜索
qmd vsearch "agent 相关"
```

### 3. 获取文档
```bash
qmd get memory/daily/2026-02-25.md
qmd get memory/MEMORY.md:50 -l 20  # 从第50行开始，获取20行
```

## 搜索模式对比

| 命令 | 算法 | 特点 |
|------|------|------|
| `qmd query` | BM25 + 向量 + 重排序 | 最准确，推荐 |
| `qmd search` | BM25 全文 | 快速关键词 |
| `qmd vsearch` | 向量相似度 | 语义搜索 |

## 输出格式

```bash
qmd query "搜索词" --md      # Markdown
qmd query "搜索词" --json    # JSON
qmd query "搜索词" --csv     # CSV
qmd query "搜索词" --xml     # XML
qmd query "搜索词" --files   # 文件列表
```

## 与现有工具对比

| 工具 | 类型 | 特点 |
|------|------|------|
| **QMD** | 本地 | BM25 + 向量 + 重排序 |
| OpenClaw Memory | 原生 | memory_search |
| memU | 主动记忆 | 24/7 Agent 记忆 |
| ripgrep | 文本 | 快速正则 |

## MCP 集成

QMD 支持 Model Context Protocol，可与 AI Agent 集成：

```bash
# 启动 MCP 服务器
qmd mcp --http --port 8181

# Agent 可通过 MCP 调用 QMD 搜索
```

## 相关资源

- npm: https://www.npmjs.com/package/@tobilu/qmd
- 已安装位置: `~/.npm-global/bin/qmd`

## 使用场景

- 本地知识库搜索
- 与 OpenClaw 记忆系统集成
- AI Agent RAG (检索增强生成)
- 大规模 Markdown 文档索引
