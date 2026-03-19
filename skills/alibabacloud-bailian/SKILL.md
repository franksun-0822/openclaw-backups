---
name: alibabacloud-bailian
description: 阿里云百炼大模型API调用，支持Qwen、通义千问等系列模型
homepage: https://bailian.aliyun.com
metadata: {"clawdbot":{"emoji":"🔮","requires":{"bins":["node"],"env":["ALIBABACLOUD_BAILIAN_API_KEY"]},"primaryEnv":"ALIBABACLOUD_BAILIAN_API_KEY"}}
---

# 阿里云百炼 (Alibaba Cloud Bailian)

阿里云百炼大模型服务平台，提供通义千问(Qwen)系列模型API访问。

## 配置

API Key 存储在 `_meta.json` 中，也可通过环境变量 `ALIBABACLOUD_BAILIAN_API_KEY` 设置。

**当前API Key**: `sk-sp-8b5cd6087bf04717a58ca178b0e355ea`

**⚠️ 如连接失败**: 请从 [阿里云控制台](https://dashscope.console.aliyun.com/apiKey) 重新获取API Key并更新 `_meta.json` 文件。

## 支持的模型

| 模型 | 说明 | 适用场景 |
|------|------|----------|
| qwen-max | 通义千问Max | 复杂推理、创意写作 |
| qwen-plus | 通义千问Plus | 通用任务、性价比最佳 |
| qwen-turbo | 通义千问Turbo | 快速响应、简单任务 |
| qwen-coder-plus | 代码专用 | 编程、代码审查 |
| qwen-vl-plus | 视觉理解 | 图片分析、OCR |

---

## 🚀 Coding Plan (代码生成专用)

孙总专用的代码生成方案，针对编程任务深度优化。

### 特性
- **专用模型**: `qwen-coder-plus` (代码生成最强模型)
- **优化参数**: temperature=0.3 (稳定输出)
- **输出规范**: 自动包含注释、示例、注意事项

### 使用方法

```bash
# 1. 直接生成代码
node {baseDir}/scripts/coding.mjs "写一个Python爬虫抓取网页标题" --lang python

# 2. 代码审查
node {baseDir}/scripts/coding.mjs "./src/app.js" --review

# 3. 解释技术概念
node {baseDir}/scripts/coding.mjs "解释什么是Python装饰器" --explain

# 4. 优化现有代码
node {baseDir}/scripts/coding.mjs "优化这段代码的性能" --optimize
```

### 支持的编程语言
`--lang` 参数支持: `python`, `javascript`, `typescript`, `java`, `go`, `rust`, `c`, `cpp`, `csharp`, `ruby`, `php`, `swift`, `kotlin`, `sql` 等

### 示例输出

输入:
```bash
node coding.mjs "写一个快速排序算法" --lang python
```

输出包含:
1. ✅ 完整的代码实现
2. 📝 详细注释说明
3. 💡 使用示例
4. 📊 复杂度分析
5. 🔍 关键思路解释

---

## 📋 Plan 管理系统

支持多方案切换，适应不同使用场景。

### 查看所有方案
```bash
node {baseDir}/scripts/plan.mjs list
```

### 切换方案
```bash
# 切换到Coding方案
node {baseDir}/scripts/plan.mjs switch coding

# 切换到通用方案
node {baseDir}/scripts/plan.mjs switch general
```

### 内置方案

| 方案 | 模型 | 温度 | 适用场景 |
|------|------|------|----------|
| **coding** | qwen-coder-plus | 0.3 | 代码生成、编程任务 |
| **general** | qwen-plus | 0.7 | 日常对话、通用问答 |
| **creative** | qwen-max | 0.9 | 创意写作、内容生成 |
| **analysis** | qwen-max | 0.2 | 数据分析、逻辑推理 |

---

## 🔧 基础脚本

### 测试连接
```bash
node {baseDir}/scripts/test.mjs
```

### 通用对话
```bash
# 默认使用当前plan的模型
node {baseDir}/scripts/chat.mjs "你好"

# 指定模型
node {baseDir}/scripts/chat.mjs "写代码" --model qwen-coder-plus

# 设置系统提示词
node {baseDir}/scripts/chat.mjs "你好" --system "你是一个专业助手"
```

---

## 🔑 获取API Key

1. 访问 [阿里云百炼控制台](https://bailian.aliyun.com)
2. 进入 "API-KEY 管理"
3. 创建新的 API Key
4. 复制 Key 并更新 `_meta.json` 中的 `ALIBABACLOUD_BAILIAN_API_KEY` 值

## 📚 参考文档
- [阿里云百炼文档](https://help.aliyun.com/zh/model-studio/getting-started/what-is-model-studio)
- [DashScope API文档](https://dashscope.console.aliyun.com/docs)
