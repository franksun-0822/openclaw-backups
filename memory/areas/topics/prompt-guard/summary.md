# Prompt Guard

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ⚠️ 部分安装 |
| npm 包 | `prompt-guard` v0.0.1 |
| Skill | `prompt-injection-guard` v1.0.0 (待安装) |
| 来源 | npm / ClawHub |
| 技术栈 | TypeScript |

## 安装状态

### npm 库版本 ✅
```bash
npm install -g prompt-guard
```
- 位置: `~/.npm-global/lib/node_modules/prompt-guard/`
- 类型: TypeScript 库 (非 CLI)
- 用途: 在代码中导入使用

### ClawHub Skill 版本 ⏳
```bash
clawhub install prompt-injection-guard --dir skills
```
- 状态: 速率限制，等待安装
- 功能: Prompt injection 防御

## npm 库使用方法

```typescript
import guard from "prompt-guard";

// 检测 prompt injection
const result = guard.detect(userInput);
if (result.isMalicious) {
  console.log("检测到恶意输入!");
}
```

## 核心功能

```json
[
  {
    "id": "prompt-guard-func-001",
    "fact": "Prompt Injection 检测",
    "category": "security",
    "timestamp": "2026-02-25",
    "status": "partial"
  },
  {
    "id": "prompt-guard-func-002",
    "fact": "恶意输入拦截",
    "category": "security",
    "timestamp": "2026-02-25",
    "status": "pending"
  },
  {
    "id": "prompt-guard-func-003",
    "fact": "系统指令保护",
    "category": "security",
    "timestamp": "2026-02-25",
    "status": "pending"
  }
]
```

## 待完成

- [ ] 安装 ClawHub Skill 版本 (稍后重试)
- [ ] 测试 prompt injection 检测
- [ ] 配置保护规则

## 备注

- 2026-02-25: 用户确认稍后重试安装 Skill 版本 (ClawHub 速率限制)

## 相关资源

- npm: https://www.npmjs.com/package/prompt-guard
- Skill: prompt-injection-guard (ClawHub)
