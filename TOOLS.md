# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:

- Camera names and locations
- SSH hosts and aliases
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras

- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH

- home-server → 192.168.1.100, user: admin

### TTS

- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

## API Keys

### 阿里云百炼 (Alibaba Cloud Bailian)
- **用途**: 通义千问(Qwen)系列大模型API
- **API Key**: `sk-sp-8b5cd6087bf04717a58ca178b0e355ea`
- **环境变量**: `ALIBABACLOUD_BAILIAN_API_KEY`
- **Skill位置**: `skills/alibabacloud-bailian/`
- **状态**: ⚠️ 已配置但API Key验证失败，可能需要从阿里云控制台重新获取
- **支持的模型**:
  - `qwen-max` - 最强能力
  - `qwen-plus` - 均衡选择
  - `qwen-turbo` - 快速响应
  - `qwen-coder-plus` - 代码专用

#### 🚀 Coding Plan (代码生成专用)
针对编程任务优化的方案配置：

| 配置项 | 值 |
|--------|-----|
| **模型** | qwen-coder-plus |
| **温度** | 0.3 (稳定输出) |
| **最大Token** | 4000 |

**Coding专用脚本**:
```bash
# 生成代码
node skills/alibabacloud-bailian/scripts/coding.mjs "写Python爬虫" --lang python

# 代码审查
node skills/alibabacloud-bailian/scripts/coding.mjs "./src/app.js" --review

# 解释概念
node skills/alibabacloud-bailian/scripts/coding.mjs "解释装饰器" --explain

# 优化代码
node skills/alibabacloud-bailian/scripts/coding.mjs "优化这段代码" --optimize
```

**Plan管理**:
```bash
# 查看所有方案
node skills/alibabacloud-bailian/scripts/plan.mjs list

# 切换方案 (coding/general/creative/analysis)
node skills/alibabacloud-bailian/scripts/plan.mjs switch coding
```

#### 基础使用
```bash
# 测试连接
node skills/alibabacloud-bailian/scripts/test.mjs

# 通用对话
node skills/alibabacloud-bailian/scripts/chat.mjs "你好"
```

- **获取新Key**: https://dashscope.console.aliyun.com/apiKey

---

Add whatever helps you do your job. This is your cheat sheet.
