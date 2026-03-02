<name>skill-template</name>
<description>OpenClaw Skill 模板示例，可作为开发新技能的起点</description>
<version>1.0.0</version>
<author>OpenClaw Team</author>

# Skill Template

这是一个标准的 OpenClaw Skill 模板，展示了 Skill 的基本结构和规范。

## 使用方法

1. 复制此目录作为新技能的起点
2. 修改 SKILL.md 中的元数据
3. 添加你的技能逻辑
4. 使用 `oskm install . --link` 进行开发测试

## 文件结构

```
skill-template/
├── SKILL.md          # 必需：技能描述（本文件）
├── README.md         # 可选：详细文档
└── package.json      # 可选：NPM 配置
```

## SKILL.md 规范

元数据标签（放在文件开头）：
- `<name>` - 技能名称
- `<description>` - 简短描述
- `<version>` - 版本号
- `<author>` - 作者

## 最佳实践

1. 保持 SKILL.md 简洁，重点说明触发条件和预期行为
2. 复杂功能在 README.md 中详细说明
3. 使用语义化版本号（SemVer）
4. 提供清晰的示例

## 触发关键词

- "使用 skill-template"
- "运行模板示例"
- "展示 skill 结构"

## 功能示例

当用户提及此 skill 时，我会：
1. 展示当前 skill 的结构
2. 解释每个文件的作用
3. 提供开发建议