# memU - 24/7 主动记忆系统

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ✅ 已安装 (PyPI 版本) |
| 来源 | GitHub (NevaMind-AI/memU) |
| PyPI 版本 | v0.2.2 |
| 源码版本 | v1.4.0 |
| 位置 | `tools/memU/` |
| 技术栈 | Python 3.12+ / 3.13+ + Rust |
| PyPI | memu-py |

## 核心功能

```json
[
  {
    "id": "memu-func-001",
    "fact": "24/7 主动记忆 - 持续捕获和理解用户意图",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "memu-func-002",
    "fact": "降低 LLM Token 成本 - 缓存洞察，避免冗余调用",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "memu-func-003",
    "fact": "文件系统式记忆 - 类似文件系统的层级结构",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "memu-func-004",
    "fact": "跨引用链接 - 记忆相互引用，构建知识图谱",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  }
]
```

## 安装状态

### 已完成 ✅
- ✅ 从 GitHub 克隆仓库 (tools/memU/)
- ✅ PyPI 安装 (`pip install memu-py` → v0.2.2)
- ✅ 依赖检查 (anthropic, openai, pydantic, fastapi 等)
- ✅ 示例代码已下载

### 注意事项
- PyPI 版本 (0.2.2) 与源码版本 (1.4.0) 不同
- 完整功能需要本地构建 (Rust + maturin)
- 示例代码位于 `tools/memU/examples/`

## 文件系统式记忆结构

```
memory/
├── preferences/              # 偏好
│   ├── communication_style.md
│   └── topic_interests.md
├── relationships/            # 关系
│   ├── contacts/
│   └── interaction_history/
├── knowledge/                # 知识
│   ├── domain_expertise/
│   └── learned_skills/
└── context/                  # 上下文
    ├── recent_conversations/
    └── pending_tasks/
```

| 文件系统 | memU 记忆 |
|----------|-----------|
| 📁 Folders | 🏷️ Categories (自动组织主题) |
| 📄 Files | 🧠 Memory Items (事实、偏好、技能) |
| 🔗 Symlinks | 🔄 Cross-references (相关记忆链接) |
| 📂 Mount points | 📥 Resources (对话、文档、图片) |

## 核心特性

| 特性 | 说明 |
|------|------|
| 🤖 24/7 主动代理 | 持续后台运行，永不休眠 |
| 🎯 用户意图捕获 | 自动理解和记忆用户目标、偏好 |
| 💰 成本高效 | 缓存洞察，减少冗余 LLM 调用 |
| 🗄️ 结构化记忆 | 文件系统式层级结构 |
| 🔗 知识图谱 | 记忆相互引用，构建连接网络 |

## 与现有记忆系统对比

| 系统 | 类型 | 特点 |
|------|------|------|
| clawdbot 三层记忆 | 手工管理 | MEMORY.md + daily + topics |
| **memU** | 自动管理 | 24/7 主动捕获，文件系统式 |
| OpenClaw Memory | 原生 | memory_search, memory_get |

## 使用方式

```python
from memu.app import MemoryService

# 初始化记忆服务
memory = MemoryService()

# 处理对话并提取记忆
await memory.process_conversation(conversation)

# 生成记忆分类文件
categories = await memory.extract_categories()
```

## 示例代码

位于 `tools/memU/examples/`:
- `example_1_conversation_memory.py` - 对话记忆
- `example_2_skill_extraction.py` - 技能提取
- `example_3_multimodal_memory.py` - 多模态记忆
- `example_4_openrouter_memory.py` - OpenRouter 集成
- `langgraph_demo.py` - LangGraph 集成

## 相关资源

- GitHub: https://github.com/NevaMind-AI/memU
- PyPI: https://pypi.org/project/memu-py/
- 文档: `tools/memU/README.md`
- 示例: `tools/memU/examples/`
- 官网: https://memu.bot
