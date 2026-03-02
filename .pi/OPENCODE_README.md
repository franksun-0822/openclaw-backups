# OpenCode 安装与配置指南

## ✅ 安装状态

**安装时间**: 2026-02-24  
**安装状态**: ✅ 已完成

### 已安装组件

| 组件 | 版本 | 用途 |
|------|------|------|
| opencode-studio-server | 2.2.2 | OpenCode Studio 后端服务器 |
| @opencode-ai/sdk | 1.2.10 | OpenCode 官方 SDK |

---

## 📖 什么是 OpenCode?

OpenCode 是一个**开源的 AI 编程助手**，类似于 Claude Code，可以帮你:

- 🤖 自动生成、修改、重构代码
- 💬 通过自然语言与代码库交互
- 🔍 理解和分析项目结构
- 📝 编写文档和测试
- 🐛 调试和修复问题

---

## 🚀 快速开始

### 1. 配置 API Key (必需)

OpenCode 需要 AI 模型的 API Key 才能工作。

#### 方式一: 环境变量 (推荐)

```bash
# OpenAI
export OPENAI_API_KEY='sk-your-openai-key'

# Anthropic (Claude)
export ANTHROPIC_API_KEY='sk-ant-your-anthropic-key'

# Google (Gemini)
export GOOGLE_API_KEY='your-google-api-key'
```

添加到 `~/.zshrc` 使其持久化:
```bash
echo 'export OPENAI_API_KEY="sk-your-key"' >> ~/.zshrc
source ~/.zshrc
```

#### 方式二: 配置文件

创建 `~/.config/opencode/config.json`:

```json
{
  "providers": {
    "openai": {
      "apiKey": "your-openai-key"
    },
    "anthropic": {
      "apiKey": "your-anthropic-key"
    },
    "google": {
      "apiKey": "your-google-key"
    }
  }
}
```

---

### 2. 启动 OpenCode Studio Server

```bash
# 启动服务器
opencode-studio-server

# 服务器将在默认端口 3000 运行
# 访问: http://localhost:3000
```

指定端口:
```bash
opencode-studio-server --port 8080
```

---

### 3. 使用 OpenCode

启动服务器后，你可以通过以下方式使用 OpenCode:

#### Web 界面
- 打开浏览器访问 `http://localhost:3000`
- 在 Web 界面中与 AI 编程助手交互
- 上传文件、发送消息、接收代码建议

#### VS Code 插件
- 在 VS Code 扩展商店搜索 "OpenCode"
- 安装插件并配置 API Key
- 在编辑器中直接调用 AI 辅助编程

#### 编程 SDK
```typescript
import { OpencodeAI } from '@opencode-ai/sdk';

const client = new OpencodeAI({
  apiKey: process.env.OPENAI_API_KEY
});

// 使用 SDK 编写自动化脚本
```

---

## 📝 常用命令

```bash
# 启动服务器
opencode-studio-server

# 查看帮助
opencode-studio-server --help

# 指定端口
opencode-studio-server --port 8080

# 后台运行
nohup opencode-studio-server > ~/opencode.log 2>&1 &
```

---

## 🔌 与 OpenClaw 集成

你可以将 OpenCode 与 OpenClaw 结合使用，形成完整的 AI 工作流:

| 工具 | 用途 | 场景 |
|------|------|------|
| **OpenClaw** | 日常任务自动化 | 文件管理、消息通知、数据同步 |
| **OpenCode** | 代码开发辅助 | 编程、调试、代码审查 |

### 集成示例

```bash
# 1. 使用 OpenClaw 监控文件变化
clawcamera daemon  # 监控并截图

# 2. 使用 OpenCode 分析截图中的代码
# 在 OpenCode Web 界面中上传截图
# 询问:"这个代码有什么问题?"

# 3. 使用 OpenClaw 自动修复
clawnotes create "代码问题" "OpenCode 发现的 bug..."
```

---

## 📚 学习资源

### 已收藏的相关文章 (在 Cubox 中)

1. **3分钟完成 Windows 版本 openCode**
   - 快速安装教程

2. **OpenCode 手把手傻瓜式配置- Claude Code最强平替!**
   - 详细配置指南

3. **OpenCode IDE: 让你的编辑器瞬间变智能**
   - IDE 集成教程

4. **从零玩转 OpenCode：部署+配置+插件开发全流程实战**
   - 完整实战教程

5. **OpenCode 进阶学习笔记 01：从文件系统开始，打造真正"有记忆"的 AI 助手**
   - 高级功能学习

### 社区资源

- **GitHub**: 搜索 "opencode" 找到多个相关项目
- **插件生态**: `oh-my-opencode` - 插件框架
- **认证插件**: `opencode-copilot-auth`, `opencode-antigravity-auth`

---

## ⚠️ 注意事项

### 1. API Key 安全
- ❌ **不要将 API Key 提交到 Git**
- ✅ 使用环境变量或配置文件
- ✅ 将 config.json 添加到 .gitignore

### 2. 费用控制
- OpenAI/Anthropic API 按用量计费
- 建议设置预算提醒
- 监控 API 使用量

### 3. 模型选择
- **GPT-4**: 最强大的通用模型
- **Claude**: 长文本处理能力强
- **Gemini**: Google 生态集成好
- 根据任务选择合适模型

---

## 🔧 故障排除

### 问题: 无法启动服务器
```bash
# 检查端口占用
lsof -i :3000

# 使用其他端口
opencode-studio-server --port 8080
```

### 问题: API Key 无效
```bash
# 检查环境变量
echo $OPENAI_API_KEY

# 重新配置
export OPENAI_API_KEY='sk-your-key'
```

### 问题: 无法访问 Web 界面
```bash
# 检查服务器是否运行
ps aux | grep opencode-studio-server

# 查看日志
tail -f ~/opencode.log
```

---

## 🎯 下一步建议

1. **配置 API Key**
   - 选择你的 AI 提供商 (OpenAI/Anthropic/Google)
   - 获取 API Key
   - 配置到环境变量或配置文件

2. **启动并测试**
   ```bash
   opencode-studio-server
   ```
   - 访问 http://localhost:3000
   - 发送测试消息
   - 验证 AI 响应

3. **探索功能**
   - 代码生成
   - 代码审查
   - 重构建议
   - 文档编写

4. **与现有工具集成**
   - 与 OpenClaw 配合
   - 与 Obsidian 笔记系统结合
   - 建立完整的 AI 工作流

---

## 📞 需要帮助?

- 查看 Cubox 中收藏的 OpenCode 教程文章
- 运行 `opencode-studio-server --help`
- 搜索 GitHub 上的 opencode 相关项目

---

*OpenCode 安装完成！开始你的 AI 编程之旅吧！* 🚀
