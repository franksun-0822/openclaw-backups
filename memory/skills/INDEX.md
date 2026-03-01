# 招财技能库索引 (Skill Index)

> 标准化Agent Skill目录  
> 采用渐进式披露设计：SKILL.md快速参考 → REFERENCE.md深度文档  
> 更新：2026-02-27

---

## 可用技能列表

| Skill | 描述 | 使用场景 | 状态 |
|-------|------|----------|------|
| **layered-architecture** | 4层处理架构 (L1→L2→L3→L4) | 复杂请求处理、架构设计 | ✅ 可用 |
| **feedback-learning** | 反馈学习机制 (A/B测试) | 持续优化、错误修正 | ✅ 可用 |
| **system-architecture** | 分层智能系统 v5.0 | 完整系统设计、生产部署 | ✅ 可用 |
| **migration-guide** | 系统迁移方案 | 换机备份、环境恢复 | ✅ 可用 |
| **structured-thinking** | 结构化思维训练 | 问题分析、决策制定 | ✅ 可用 |
| **rag-optimization** | RAG检索优化 | 知识库、记忆检索 | ✅ 可用 |
| **workflow-engine** | SOP工作流引擎 | 严格流程执行、质量保证 | ✅ 可用 |
| **optimization-engine** | 优化执行引擎 | 双层路由、思考链 | ✅ 可用 |
| **rag-optimization-engine** | RAG优化引擎 | 智能切分、两阶段检索 | ✅ 可用 |

---

## 快速使用

### 查找技能
```bash
ls ~/.openclaw/workspace/memory/skills/
```

### 阅读技能
```bash
# 快速参考（<1000 tokens）
cat ~/.openclaw/workspace/memory/skills/{skill-name}/SKILL.md

# 深度文档（按需加载）
cat ~/.openclaw/workspace/memory/skills/{skill-name}/REFERENCE.md

# 实战示例
cat ~/.openclaw/workspace/memory/skills/{skill-name}/EXAMPLES.md
```

---

## 技能设计标准

每个Skill遵循以下结构：

```
skill-name/
├── SKILL.md          # 必需：快速参考（核心信息）
├── REFERENCE.md      # 可选：深度文档（详细实现）
├── EXAMPLES.md       # 可选：实战示例
├── scripts/          # 可选：执行脚本
└── templates/        # 可选：模板文件
```

### SKILL.md 模板

```yaml
---
name: skill-name
description: >
  When to use this skill.
  Use when: [触发条件]
  Requires: [依赖]
  Outputs: [输出]
---

# Skill标题

## Quick Start
```
快速使用代码/命令
```

## 核心概念
| 概念 | 说明 |
|------|------|
| A | ... |
| B | ... |

## Workflow
1. 步骤1
2. 步骤2

For details, see [REFERENCE.md](REFERENCE.md).
```

---

## 技能演进路线

### Phase 1: 现有Skill重构 ✅
- [x] layered-architecture
- [x] feedback-learning
- [x] system-architecture
- [x] migration-guide
- [x] structured-thinking
- [x] rag-optimization

### Phase 2: 新增实用Skill (规划中)
- [ ] api-integration (API集成)
- [ ] code-review (代码审查)
- [ ] data-analysis (数据分析)
- [ ] report-generation (报告生成)

### Phase 3: Skill生态 (长期)
- [ ] 发布到ClawHub
- [ ] 版本管理
- [ ] 依赖管理

---

## 使用建议

1. **快速查询**：先读SKILL.md（30秒了解）
2. **深度实现**：需要时读REFERENCE.md
3. **复制修改**：基于现有Skill创建新Skill
4. **持续更新**：使用后反馈，持续优化

---

**技能库版本**: v1.0  
**最后更新**: 2026-02-27 19:16  
**技能数量**: 9
