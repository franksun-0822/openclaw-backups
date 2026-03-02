# Agent 主从架构配置

> 基于 Superpowers Skills 的 Master-SubAgent 架构

---

## 📐 架构概览

```
┌─────────────────────────────────────────┐
│         Master Agent (主控)              │
│  - 任务分解 (writing-plans)              │
│  - 子Agent调度 (sessions_spawn)          │
│  - 结果整合                              │
│  - 质量控制 (verification-before-completion) │
└─────────────────────────────────────────┘
                    │
    ┌───────────────┼───────────────┬───────────────┐
    ▼               ▼               ▼               ▼
┌────────┐    ┌────────┐    ┌────────┐    ┌────────────┐
│ @coder │    │ @writer│    │ @tester│    │@copywriter│
│代码开发│    │文档编写│    │测试验证│    │ 文案创作   │
└────────┘    └────────┘    └────────┘    └────────────┘
                                              │
    ┌────────────┐                    ┌───────┴───────┐
    │ @reviewer  │                    │@media-editor  │
    │ 代码审查   │                    │ 媒体剪辑      │
    └────────────┘                    └───────────────┘
                                              │
                                      ┌───────────────┐
                                      │@media-operator │
                                      │ 媒体运营       │
                                      └───────────────┘
```

---

## 🎯 Agent 角色定义

### Master Agent

**职责**: 任务调度主控

**使用技能**:
- `writing-plans` - 任务分解规划
- `subagent-driven-development` - 子Agent调度
- `requesting-code-review` - 代码审查
- `verification-before-completion` - 完成验证

**工作流**:
```
1. writing-plans
   └── 任务分解 → 子任务列表

2. subagent-driven-development
   ├── 调用 @coder (代码开发)
   ├── 调用 @writer (文档编写)
   ├── 调用 @tester (测试验证)
   └── 收集结果

3. requesting-code-review (可选)
   └── 调用 @reviewer (代码审查)

4. verification-before-completion
   └── 质量检查 → 最终交付
```

### Sub Agents

| Agent | 职责 | 核心技能 | 配置文件 |
|-------|------|----------|----------|
| **@coder** | 代码开发 | Vibe Coding, Systematic Debugging, TDD | `agents/coder/SOUL.md` |
| **@writer** | 文档编写 | Technical Writing | `agents/writer/SOUL.md` |
| **@tester** | 测试验证 | Test-Driven Development | `agents/tester/SOUL.md` |
| **@reviewer** | 代码审查 | Code Review | `agents/reviewer/SOUL.md` |
| **@copywriter** | 文案创作 | Copywriting, AIDA/SCQA模型 | `agents/copywriter/SOUL.md` |
| **@media-editor** | 媒体剪辑 | Video Editing, 平台适配 | `agents/media-editor/SOUL.md` |
| **@media-operator** | 媒体运营 | Growth Strategy, 数据分析 | `agents/media-operator/SOUL.md` |

---

## 🛠️ 使用方法

### 方法1: 直接命令调用

```bash
# 调度任务
./tools/master-scheduler.sh "开发用户登录功能"

# 输出会显示推荐的子Agent调用方式
```

### 方法2: 对话中直接使用

**开发任务示例**:
```
用户: "帮我开发一个用户认证功能"

Master Agent:
"我来为您开发这个功能。按照 Superpowers 工作流：

1️⃣ **任务分解** (writing-plans)
   - 数据库设计
   - API接口开发
   - 前端页面
   - 测试用例

2️⃣ **子Agent执行**
   调用 @coder 进行架构设计...
   调用 @coder 实现核心代码...
   调用 @tester 编写测试...
   调用 @writer 编写文档...

3️⃣ **代码审查** (requesting-code-review)
   调用 @reviewer 审查关键代码

4️⃣ **完成验证** (verification-before-completion)
   ✅ 所有子任务完成
   ✅ 代码质量达标
   ✅ 测试通过

**最终交付**:
[整合所有子Agent结果，输出完整交付物]"
```

### 方法3: 程序化调用

```bash
# 调用 coder
openclaw sessions_spawn \
  --agent coder \
  --task "实现用户登录API" \
  --mode session

# 调用 tester
openclaw sessions_spawn \
  --agent tester \
  --task "编写登录功能测试" \
  --mode session

# 调用 reviewer
openclaw sessions_spawn \
  --agent reviewer \
  --task "审查登录功能代码" \
  --mode session
```

---

## 📁 配置文件位置

```
workspace/
├── agents/
│   ├── master/
│   │   └── SOUL.md          # Master Agent 配置
│   ├── coder/
│   │   └── SOUL.md          # Coder Agent 配置
│   ├── writer/
│   │   └── SOUL.md          # Writer Agent 配置
│   ├── tester/
│   │   └── SOUL.md          # Tester Agent 配置
│   └── reviewer/
│       └── SOUL.md          # Reviewer Agent 配置
├── tools/
│   └── master-scheduler.sh  # 调度脚本
└── AGENTS.md                # 本文件
```

---

## ✅ 使用检查清单

- [ ] 任务是否已分解为子任务？
- [ ] 是否选择了合适的子Agent？
- [ ] 上下文是否完整传递给子Agent？
- [ ] 子Agent结果是否已收集？
- [ ] 是否执行了 verification-before-completion？
- [ ] 结果是否已整合输出？

---

## 🎁 示例场景

### 场景1: 开发新功能
```
任务: 开发用户注册功能

Master Agent 执行:
1. 分解: 数据库设计 + API开发 + 前端页面 + 测试
2. 调用 @coder: 设计用户表结构
3. 调用 @coder: 实现注册API
4. 调用 @tester: 编写注册测试
5. 调用 @writer: 编写API文档
6. 调用 @reviewer: 审查代码
7. 验证: 所有检查通过
8. 输出: 完整交付物
```

### 场景2: 编写文档
```
任务: 编写项目README

Master Agent 执行:
1. 分解: 大纲规划 + 内容编写 + 审查
2. 调用 @writer: 规划文档结构
3. 调用 @writer: 编写文档内容
4. 调用 @reviewer: 审查文档质量
5. 验证: 文档完整准确
6. 输出: 最终README
```

### 场景3: Bug修复
```
任务: 修复登录失败的bug

Master Agent 执行:
1. 分解: 问题分析 + 修复实现 + 回归测试
2. 调用 @tester: 复现问题
3. 调用 @coder: 分析根因
4. 调用 @coder: 实现修复
5. 调用 @tester: 回归测试
6. 验证: 问题已修复，无回归
7. 输出: 修复报告
```

---

## 🔗 相关资源

- **Superpowers Skills**: `skills/superpowers/`
  - `writing-plans/`
  - `subagent-driven-development/`
  - `requesting-code-review/`
  - `verification-before-completion/`
  - `test-driven-development/`
  - `systematic-debugging/`

- **三层记忆系统**: `memory/`
  - 项目经验沉淀
  - Agent协作记录
  - 最佳实践积累

---

*配置创建时间: 2026-02-25*  
*基于 Superpowers Skills v1.0*
