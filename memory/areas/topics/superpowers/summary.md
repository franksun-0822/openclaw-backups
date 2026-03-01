# Superpowers Skills - AI工程化流水线

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ✅ 已安装 + 测试通过 |
| 来源 | CodingCossack/agent-skills-library |
| 上游 | obra/superpowers |
| 位置 | `skills/superpowers/` |
| Skills数量 | 14个 |
| 测试状态 | ✅ 核心技能已验证 |

## 核心功能

```json
[
  {
    "id": "superpowers-func-001",
    "fact": "系统化调试 - 四阶段根因分析（调查→分析→假设→实施）",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active",
    "tested": "✅ 已验证"
  },
  {
    "id": "superpowers-func-002",
    "fact": "完成前验证 - 声称完成前必须验证的清单",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active",
    "tested": "✅ 已验证"
  },
  {
    "id": "superpowers-func-003",
    "fact": "代码审查 - 子代理驱动的审查流程",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "superpowers-func-004",
    "fact": "子代理驱动开发 - 任务分解与子代理编排",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "superpowers-func-005",
    "fact": "测试驱动开发 - 先写失败测试再实现",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active",
    "tested": "✅ 已验证"
  }
]
```

## 工程化流水线

### 开发流程
```
编写计划 → 子代理开发 → 调试 → TDD → 代码审查 → 验证 → 完成
```

### 关键原则
1. **3次修复失败 = 架构问题** → 停止并升级
2. **无根因调查不修复** → 症状修复是失败
3. **审查后每个任务** → 防止问题累积
4. **声称完成前验证** → 质量保证

## 测试验证结果

### ✅ Test-Driven Development
- **测试脚本**: `tools/test-superpowers.sh`
- **结果**: RED → GREEN → REFACTOR 流程完整
- **验证**: 3/3 测试用例通过

### ✅ Systematic Debugging
- **测试脚本**: `tools/test-debugging.sh`
- **结果**: 四阶段流程成功定位并修复问题
- **验证**: 根因分析 → 修复 → 验证通过

### ✅ Verification Before Completion
- **测试脚本**: `tools/test-verification.sh`
- **结果**: 5步验证流程正确执行
- **验证**: 证据先于声明，无Red Flags

## Skills 列表

| Skill | 用途 | 优先级 | 测试状态 |
|-------|------|--------|----------|
| systematic-debugging | 系统化调试 | ⭐⭐⭐ | ✅ 已验证 |
| verification-before-completion | 完成前验证 | ⭐⭐⭐ | ✅ 已验证 |
| requesting-code-review | 请求代码审查 | ⭐⭐⭐ | - |
| subagent-driven-development | 子代理驱动开发 | ⭐⭐ | - |
| test-driven-development | 测试驱动开发 | ⭐⭐ | ✅ 已验证 |
| executing-plans | 执行计划 | ⭐⭐ | - |
| writing-plans | 编写计划 | ⭐ | - |
| receiving-code-review | 接收代码审查 | ⭐ | - |
| finishing-a-development-branch | 完成开发分支 | ⭐ | - |
| using-git-worktrees | Git Worktrees | ⭐ | - |
| using-superpowers | 使用Superpowers | ⭐ | - |
| dispatching-parallel-agents | 并行代理 | ⭐ | - |
| brainstorming | 头脑风暴 | ⭐ | - |
| writing-skills | 编写技能 | ⭐ | - |

## 使用方式

在对话中直接引用：
```
"使用 systematic-debugging 分析这个问题"
"按照 verification-before-completion 验证"
"遵循 requesting-code-review 流程"
```

## 相关资源

- 使用指南：`docs/superpowers-guide.md`
- 测试脚本：`tools/test-*.sh`
- 原始仓库：https://github.com/CodingCossack/agent-skills-library
- 上游仓库：https://github.com/obra/superpowers
