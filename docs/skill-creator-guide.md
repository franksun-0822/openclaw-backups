# Skill-Creator 使用指南

Skill-Creator 是创建和管理 OpenClaw Skills 的工具套件。

## 已安装工具

| 工具 | 用途 | 位置 |
|------|------|------|
| `init_skill.py` | 初始化新 Skill | `tools/skill-creator/init_skill.py` |
| `package_skill.py` | 打包 Skill | `tools/skill-creator/package_skill.py` |
| `quick_validate.py` | 快速验证 | `tools/skill-creator/quick_validate.py` |

## 快速开始

### 1. 创建新 Skill

```bash
# 基础用法
python3 tools/skill-creator/init_skill.py my-skill --path skills/

# 带资源目录
python3 tools/skill-creator/init_skill.py my-skill --path skills/ --resources scripts,references,assets

# 带示例文件
python3 tools/skill-creator/init_skill.py my-skill --path skills/ --examples
```

生成的 Skill 结构：
```
skills/my-skill/
├── SKILL.md              # 必需：Skill 定义和使用说明
├── scripts/              # 可选：可执行脚本
├── references/           # 可选：参考文档
└── assets/               # 可选：资源文件（模板、图片等）
```

### 2. 编辑 SKILL.md

SKILL.md 模板结构：
```yaml
---
name: my-skill
description: |
  描述 Skill 的功能和使用场景。
  这是触发 Skill 的关键，要写得清晰具体。
---

# Skill 使用说明

## 功能概述
...

## 使用示例
...
```

### 3. 打包 Skill

```bash
# 打包为 .skill 文件（可分发）
python3 tools/skill-creator/package_skill.py skills/my-skill

# 指定输出目录
python3 tools/skill-creator/package_skill.py skills/my-skill ./dist
```

### 4. 验证 Skill

```bash
# 快速验证
python3 tools/skill-creator/quick_validate.py skills/my-skill
```

## Skill 设计原则

### 1. 简洁优先
- 上下文窗口是有限的
- 只添加 Codex 不知道的信息
- 用示例代替冗长解释

### 2. 适当的自由度

| 自由度 | 适用场景 | 形式 |
|--------|----------|------|
| 高 | 多种方法都有效 | 文本说明 |
| 中 | 有推荐模式 | 伪代码/参数化脚本 |
| 低 | 操作易错 | 具体脚本 |

### 3. 渐进式披露

```
Metadata (name+description)  →  始终加载 (~100 words)
        ↓
SKILL.md body               →  触发时加载 (<5k words)
        ↓
Bundled resources           →  按需加载 (无限制)
```

## 完整示例

创建一个高德地图查询 Skill：

```bash
# 1. 初始化
python3 tools/skill-creator/init_skill.py amap-assistant --path skills/ --resources scripts

# 2. 编辑 skills/amap-assistant/SKILL.md
# 3. 添加脚本到 skills/amap-assistant/scripts/
# 4. 打包
python3 tools/skill-creator/package_skill.py skills/amap-assistant
```

## 参考文档

完整指南：`~/.npm-global/lib/node_modules/openclaw/skills/skill-creator/SKILL.md`
