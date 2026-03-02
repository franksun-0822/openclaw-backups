# Skill Template

OpenClaw Skill 开发模板

## 简介

这是一个标准的 Skill 模板，帮助开发者快速创建新的 OpenClaw Skill。

## 快速开始

```bash
# 1. 复制模板
cp -r templates/skill-template my-skill

# 2. 进入目录
cd my-skill

# 3. 修改 SKILL.md
# - 更新 <name>, <description>, <version>, <author>
# - 添加你的技能逻辑说明

# 4. 开发模式安装
oskm install . --link

# 5. 测试并迭代
```

## 开发规范

### SKILL.md 结构

```markdown
<name>skill-name</name>
<description>简短描述</description>
<version>1.0.0</version>
<author>Your Name</author>

# Skill Name

## 触发条件
- 关键词1
- 关键词2

## 功能说明
...
```

## 发布

```bash
# 1. 取消开发链接
oskm uninstall my-skill

# 2. 推送到 GitHub
git push origin main

# 3. 安装正式发布版本
oskm install https://github.com/your/repo/tree/main/my-skill
```