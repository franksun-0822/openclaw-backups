# Skill-Creator

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ✅ 已安装（已修复） |
| 工具位置 | `tools/skill-creator/` |
| 文档位置 | `docs/skill-creator-guide.md` |
| 完整文档 | `tools/skill-creator/SKILL.md` |
| 许可证 | `tools/skill-creator/license.txt` |

## 核心功能

```json
[
  {
    "id": "skill-creator-func-001",
    "fact": "init_skill.py - 初始化新 Skill 目录结构",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "skill-creator-func-002",
    "fact": "package_skill.py - 打包 Skill 为 .skill 分发文件",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  },
  {
    "id": "skill-creator-func-003",
    "fact": "quick_validate.py - 快速验证 Skill 结构",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active"
  }
]
```

## 使用方式

### 创建新 Skill
```bash
python3 tools/skill-creator/init_skill.py my-skill --path skills/ --resources scripts,references
```

### 打包 Skill
```bash
python3 tools/skill-creator/package_skill.py skills/my-skill
```

### 验证 Skill
```bash
python3 tools/skill-creator/quick_validate.py skills/my-skill
```

## Skill 设计原则

1. **简洁优先** - 只添加 Codex 不知道的信息
2. **渐进式披露** - Metadata → SKILL.md → Bundled resources
3. **适当的自由度** - 根据任务复杂度选择约束程度

## 相关资源

- 完整文档：`~/.npm-global/lib/node_modules/openclaw/skills/skill-creator/SKILL.md`
- 使用指南：`docs/skill-creator-guide.md`
