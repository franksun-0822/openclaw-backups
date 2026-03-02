# OpenClaw 2026.2.24 版本更新说明

## 📦 版本信息
- **版本号**: 2026.2.24
- **发布状态**: Unreleased (预发布)
- **上一版本**: 2026.2.23

---

## 🎯 主要更新内容

### 1️⃣ 自动回复/中止快捷键增强

**新功能:**
- 扩展独立停止短语识别 (`stop openclaw`, `stop action`, `stop run`, `stop agent`, `please stop` 等)
- 支持尾随标点符号 (如 `STOP OPENCLAW!!!`)
- 新增多语言停止关键词 (中文、西班牙语、法语、印地语、阿拉伯语、日语、德语、葡萄牙语、俄语)
- `do not do that` 被识别为停止触发器

---

### 2️⃣ Android/App 用户体验

**全新设计:**
- 原生四步引导流程
- 五个标签页架构 (Connect, Chat, Voice, Screen, Settings)
- 完整的 Connect 设置/手动模式界面
- 刷新 Android 聊天/设置界面

---

### 3️⃣ Talk/Gateway 配置

**新增功能:**
- 添加提供商无关的 Talk 配置 (向后兼容)
- 暴露 Gateway Talk ElevenLabs 配置元数据

---

### 4️⃣ 安全/审计增强

**安全改进:**
- 新增 `security.trust_model.multi_user_heuristic` 标记可能的共享用户入口
- 明确个人助理信任模型
- 为故意多用户设置提供强化指导

---

### 5️⃣ ⚠️ 破坏性变更 (Breaking Changes)

#### Heartbeat 传递限制
- Heartbeat 运行仍会执行，但**阻止直接/DM目标传递**
- 仅非DM目的地 (频道/群组) 可接收出站 heartbeat 消息

#### Docker 网络安全
- 默认阻止 Docker `network: "container:<id>"` 命名空间加入模式
- 如需保留，需设置: `agents.defaults.sandbox.docker.dangerouslyAllowContainerNamespaceJoin: true`

---

### 6️⃣ 🔧 主要修复

#### 路由/会话隔离
- 强化后续路由，防止跨频道回复回退到活动调度器
- 保留队列溢出摘要路由元数据
- 优先使用原始频道上下文

#### 安全/路由
- 共享会话跨频道回复失败关闭
- 绑定出站目标解析到当前回合源频道元数据

#### Heartbeat 路由
- 阻止 heartbeat 泄漏/垃圾信息进入 Discord 和其他DM目的地
- 默认 heartbeat 传递目标从 `last` 改为 `none`

#### Discord 修复
- 恢复运行时 DAVE 依赖
- 添加可配置的 DAVE 加入选项
- 修复阻止流式回复传递问题
- 支持代理配置

#### WhatsApp 修复
- 处理关闭状态 `440` 为非重试状态
- 阻止重连循环
- 抑制推理payload防止泄漏

#### 其他平台修复
- Matrix: 发送已读回执
- Telegram: 修复markdown格式渲染为空HTML问题
- iMessage: 强化推理抑制
- Slack: 修复DM路由分类

#### macOS 修复
- 防护所有音频输入启动路径
- 修复IME输入Return键处理
- 修复菜单栏递归子菜单注入循环
- 修复WebChat面板圆角裁剪

#### Windows 修复
- 优先使用 PowerShell 7
- 修复本地文件身份验证

---

### 7️⃣ 模型/提供商改进

- **OpenRouter**: 绕过冷却窗口，修复遗留冷却标记
- **Google**: 清理无效的负 `thinkingBudget` payload
- **SiliconFlow**: 规范化 `thinking="off"` 为 `thinking: null`
- **Bedrock**: 规范化额外的提供商别名

---

### 8️⃣ CLI 改进

- `openclaw memory search` 接受 `--query <text>`
- 修正 `openclaw doctor` 恢复提示
- 当缺少查询时发出明确错误

---

### 9️⃣ 安全增强

- 执行前清理继承的主机执行环境
- 规范化继承的 PATH 处理
- 剥离危险密钥 (`LD_*`, `DYLD_*`, `SSLKEYLOGFILE`)
- 规范化钩子会话密钥分类
- 添加 Telnyx webhook 重放检测
- 限制沙盒媒体 tmp 路径允许范围
- 拒绝硬链接 OpenClaw tmp 媒体别名
- 强制执行本地媒体根检查
- 强制执行 DM 授权
- 规范化 `@` 前缀路径
- 强制执行 `tools.fs.workspaceOnly`
- 限制默认安全二进制信任目录
- 规范化绑定挂载源路径

---

### 🔟 依赖更新

刷新关键运行时和工具包:
- Bedrock SDK
- pi 运行时栈
- OpenAI
- Google auth
- oxlint/oxfmt

(注意: `@buape/carbon` 保持固定版本)

---

## 📊 更新统计

| 类别 | 数量 |
|------|------|
| 新功能 | 15+ |
| 破坏性变更 | 2 |
| Bug修复 | 60+ |
| 安全增强 | 15+ |
| 平台支持改进 | 10+ |

---

## 🔗 参考链接

- 文档: https://docs.openclaw.ai
- GitHub: https://github.com/openclaw/openclaw
- 问题反馈: https://github.com/openclaw/openclaw/issues

---

*更新日志来源: OpenClaw CHANGELOG.md*  
*整理时间: 2026-02-25*
