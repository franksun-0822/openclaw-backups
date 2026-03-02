# GitHub 备份仓库设置指南

## 自动备份已设置 ✅

| 配置项 | 值 |
|--------|-----|
| **任务名称** | backup-conversations |
| **执行时间** | 每天晚上 21:00 (9点) |
| **备份脚本** | `tools/backup-conversations.sh` |
| **备份位置** | `backups/conversations/` |
| **目标仓库** | `franksun-0822/openclaw-backups` |

## 需要手动完成的步骤

### 步骤1: 创建 GitHub 仓库

1. 访问 https://github.com/new
2. 填写信息：
   - **Repository name**: `openclaw-backups`
   - **Description**: OpenClaw conversation and memory backups
   - **Visibility**: Private (推荐)
   - ✅ **Initialize with README**
3. 点击 **Create repository**

### 步骤2: 初始化本地仓库

```bash
cd /Users/sunhongliang/.openclaw/workspace/backups/conversations

# 初始化
git init

# 配置用户信息
git config user.email "15051766930@163.com"
git config user.name "franksun-0822"

# 添加远程仓库
git remote add origin https://github.com/franksun-0822/openclaw-backups.git

# 添加文件
git add .

# 提交
git commit -m "Initial backup"

# 推送
git push -u origin main
```

### 步骤3: 验证备份

```bash
# 手动运行一次测试
/Users/sunhongliang/.openclaw/workspace/tools/backup-conversations.sh
```

如果成功，你会在 GitHub 仓库看到备份文件。

## 备份内容

每天晚上9点自动备份：
- 📅 每日记忆记录 (`memory/daily/YYYY-MM-DD.md`)
- 📊 系统安装状态
- 🗂️ 知识图谱列表
- 🔧 其他重要配置

## 查看定时任务

```bash
# 查看所有 cron 任务
openclaw cron list

# 查看下次执行时间
openclaw cron status
```

## 手动触发备份

```bash
openclaw cron run backup-conversations
```

## 备份文件格式

```
backups/conversations/
├── 2026-02-25_21-00-00.md
├── 2026-02-26_21-00-00.md
└── ...
```

每个文件包含当天的对话摘要和系统状态。

---

**请完成步骤1和2，然后备份系统就会每天晚上9点自动运行！** 🐾
