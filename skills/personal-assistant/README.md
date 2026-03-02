# 🐾 招财个人助理 v1.0

你的专属数字管家，集成知识查询、日报推送、快速笔记、定时提醒、智能问答五大功能。

## ✨ 功能特性

| 功能 | 命令 | 说明 |
|------|------|------|
| 📚 知识查询 | `搜 {关键词}` | 搜索 Cubox 知识库 |
| 📝 快速笔记 | `记 {内容}` | 保存到 Obsidian |
| ⏰ 定时提醒 | `提醒 {事项} {时间}` | 定时通知 |
| 📊 日报推送 | `总结` | 查看收藏统计 |
| 💬 智能问答 | 直接提问 | 基于知识库回答 |

## 🚀 快速开始

### 1. 安装

```bash
cd ~/.openclaw/workspace/skills/personal-assistant
./install.sh
```

### 2. 配置

编辑配置文件：
```bash
nano ~/.openclaw/workspace/personal-assistant-config.json
```

修改：
- `user_id`: 你的飞书用户ID
- `user_name`: 你的名字
- `daily_push_time`: 日报推送时间（默认 09:00）

### 3. 测试

```bash
# 命令行测试
./run.sh "搜 OpenClaw"
./run.sh "记 明天开会"
./run.sh "总结"

# 交互模式
./run.sh --interactive
```

### 4. 飞书集成

配置 OpenClaw 使用 `feishu_handler.py` 处理飞书消息。

## 📁 文件结构

```
personal-assistant/
├── SKILL.md                 # 技能文档
├── personal_assistant.py    # 核心逻辑
├── feishu_handler.py        # 飞书消息处理器
├── run.sh                   # 启动脚本
├── install.sh               # 安装脚本
└── README.md               # 本文件
```

## 🏗️ 系统架构

```
用户 (飞书) 
    ↓
飞书 Bot
    ↓
OpenClaw Gateway
    ↓
feishu_handler.py
    ↓
personal_assistant.py
    ├── 📚 知识查询 → Cubox SQLite
    ├── 📝 快速笔记 → Obsidian
    ├── ⏰ 定时提醒 → OpenClaw Cron
    ├── 📊 日报推送 → Cubox SQLite
    └── 💬 智能问答 → Cubox SQLite
```

## 📝 使用示例

### 知识查询
```
你: 搜 系统性思维
招财: 📚 找到 5 篇相关文章
      1. 《系统之美》读书笔记
      2. 《中国顶级系统性思维：道法术器》
      ...
```

### 快速笔记
```
你: 记 明天记得给供应商发询价单
招财: ✅ 已记录到 每日信息/2026-02-19.md
```

### 定时提醒
```
你: 提醒 开会 明天下午3点
招财: ⏰ 提醒设置成功！
      事项：开会
      时间：2026-02-20 15:00
```

### 日报总结
```
你: 总结
招财: 📊 02月18日 阅读报告
      📚 共收藏 8 篇文章
      📝 总字数约 15,000 字
      
      分类分布：
        ⚡ OpenClaw: 3 篇
        🧠 认知: 2 篇
        📦 供应链: 2 篇
        📄 其他: 1 篇
```

### 智能问答
```
你: 什么是系统性思维？
招财: 🐾 关于「什么是系统性思维」，根据你的知识库：
      
      1. 《系统之美》
         系统思考是看见整体、看见关系、看见动态的能力...
      
      2. 《道法术器框架》
         道法术器是破解碎片化努力的顶级系统思维...
```

## ⚙️ 配置说明

### 配置文件位置
`~/.openclaw/workspace/personal-assistant-config.json`

### 配置项
```json
{
  "user_id": "your_feishu_user_id",
  "user_name": "主人",
  "daily_push_time": "09:00",
  "enabled_features": ["search", "note", "reminder", "summary", "qa"],
  "reminders": []
}
```

### 获取飞书用户ID
1. 在飞书中给 Bot 发一条消息
2. 查看 OpenClaw 日志中的 `sender_id`
3. 填入配置文件

## 🔄 自动化工作流

### 已配置定时任务

| 任务 | 时间 | 功能 |
|------|------|------|
| 文章迁移 | 每天 21:00 | Cubox → Obsidian 自动分类 |
| 日报推送 | 每天 09:00 | 推送昨日收藏总结 |

## 🛠️ 开发扩展

### 添加新功能

1. 在 `personal_assistant.py` 中添加处理方法
2. 在 `process()` 函数中添加命令识别
3. 更新 `SKILL.md` 文档

### 示例：添加天气查询

```python
def query_weather(self, city: str) -> str:
    """查询天气"""
    # 调用天气API
    weather = get_weather_api(city)
    return f"{city}今天{weather}"

# 在 process() 中添加
elif message.startswith("天气 "):
    return self.query_weather(message[3:])
```

## 🐛 故障排查

### 问题：搜索不到文章
- 检查 Cubox 数据库路径是否正确
- 确认 Cubox 已同步到本地
- 尝试重启 Cubox 应用

### 问题：笔记保存失败
- 检查 Obsidian 目录权限
- 确认 iCloud 已同步
- 手动创建目录测试

### 问题：飞书无响应
- 检查 OpenClaw 是否运行
- 查看飞书通道配置
- 检查用户ID是否正确

## 📝 更新日志

### v1.0.0 (2026-02-19)
- ✨ 初始版本发布
- 📚 知识查询功能
- 📝 快速笔记功能
- ⏰ 定时提醒功能
- 📊 日报推送功能
- 💬 智能问答功能

## 🤝 贡献

欢迎提交 Issue 和 PR！

## 📄 许可证

MIT License

---

*招财 🐾 - 你的数字管家*
*基于 OpenClaw + Cubox + Obsidian 构建*
