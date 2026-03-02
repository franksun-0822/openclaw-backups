# Superpowers Skills - AI工程化流水线

来自 CodingCossack/agent-skills-library 的编程工作流技能库。

## 安装位置

```
skills/superpowers/
├── README.md
└── skills/
    ├── brainstorming/              # 头脑风暴
    ├── dispatching-parallel-agents/ # 并行代理分发
    ├── executing-plans/            # 执行计划
    ├── finishing-a-development-branch/ # 完成开发分支
    ├── receiving-code-review/      # 接收代码审查
    ├── requesting-code-review/     # 请求代码审查
    ├── subagent-driven-development/ # 子代理驱动开发
    ├── systematic-debugging/       # 系统化调试 ⭐
    ├── test-driven-development/    # 测试驱动开发
    ├── using-git-worktrees/        # 使用 Git Worktrees
    ├── using-superpowers/          # 使用 Superpowers
    ├── verification-before-completion/ # 完成前验证 ⭐
    ├── writing-plans/              # 编写计划
    └── writing-skills/             # 编写技能
```

## 核心流水线（推荐工作流）

### 1. 开发阶段
```
writing-plans/          # 编写计划
    ↓
subagent-driven-development/  # 子代理驱动开发
    ↓
systematic-debugging/   # 系统化调试（如有问题）
    ↓
test-driven-development/ # 测试驱动开发
```

### 2. 审查阶段
```
requesting-code-review/  # 请求代码审查
    ↓
receiving-code-review/   # 接收并处理审查意见
    ↓
verification-before-completion/  # 完成前验证
```

### 3. 交付阶段
```
finishing-a-development-branch/  # 完成开发分支
    ↓
executing-plans/         # 执行部署计划
```

## 重点技能详解

### 🔍 Systematic Debugging（系统化调试）

**核心原则**：找到根本原因再修复，症状修复是失败

**四阶段流程**：
1. **根因调查** - 复现、检查变更、收集证据
2. **模式分析** - 找工作示例、对比参考
3. **假设测试** - 单一假设、最小测试
4. **实施修复** - 先写失败测试、单一修复、验证

**3次修复失败 = 架构问题** → 停止并升级讨论

### ✅ Verification Before Completion（完成前验证）

**核心原则**：声称完成前必须验证

**验证清单**：
- [ ] 需求实现检查
- [ ] 测试通过
- [ ] 代码审查完成
- [ ] 文档更新
- [ ] 回归测试通过

### 👥 Requesting Code Review（请求代码审查）

**代码审查代理模板**：
- 实现了什么
- 计划/需求
- Base/Head SHA
- 描述摘要

**审查反馈优先级**：
- Critical → 立即修复
- Important → 合并前修复
- Minor → 稍后处理

## 使用方式

在对话中引用技能：

```
"使用 systematic-debugging 技能分析这个问题"
"按照 requesting-code-review 流程进行代码审查"
"遵循 verification-before-completion 验证清单"
```

## 与其他技能的集成

- **skill-creator**: 使用 writing-skills 创建新技能
- **oskm**: 将创建的 skills 同步到多 Agent
- **amap**: 开发流程中使用系统化调试

## 来源

- **上游**: obra/superpowers
- **改进**: CodingCossack/agent-skills-library
- **改进点**: 更强的执行顺序、验证门控、更一致的结构

## 许可证

MIT（与上游兼容）
