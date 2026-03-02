#!/bin/bash
# backup-conversations.sh - 备份对话记录到 GitHub

set -e

BACKUP_DIR="/Users/sunhongliang/.openclaw/workspace/backups/conversations"
REPO_NAME="openclaw-backups"
GITHUB_USER="franksun-0822"
DATE=$(date +"%Y-%m-%d")
TIME=$(date +"%H-%M-%S")
BACKUP_FILE="${DATE}_${TIME}.md"

# 创建备份目录
mkdir -p "$BACKUP_DIR"

echo "[$(date)] 开始备份对话记录..."

# 收集今日对话记录
cat > "$BACKUP_DIR/$BACKUP_FILE" << EOF
# OpenClaw 对话记录备份

**备份时间**: $(date "+%Y-%m-%d %H:%M:%S")  
**时区**: Asia/Shanghai

---

## 今日记忆更新

### 主要工作
$(cat /Users/sunhongliang/.openclaw/workspace/memory/daily/${DATE}.md 2>/dev/null || echo "无今日记录")

---

## 系统安装状态

### 已安装系统
- ✅ 三层记忆系统 (MEMORY.md + daily/ + topics/)
- ✅ 高德地图 (API已配置)
- ✅ Skill-Creator
- ✅ Superpowers (14 Skills)
- ✅ Agent Browser (v0.14.0)
- ✅ memU (v0.2.2)
- ✅ QMD (v1.0.7)
- ✅ Prompt Guard (npm)

### 待安装
- ⏳ QMD (ClawHub Skill)
- ⏳ Prompt Guard (ClawHub Skill)
- ⏳ Memory Hygiene (ClawHub Skill)

---

## 知识图谱
$(ls /Users/sunhongliang/.openclaw/workspace/memory/areas/topics/ 2>/dev/null | sed 's/^/- /' || echo "无知识图谱")

---

*自动备份 by OpenClaw*
EOF

echo "[$(date)] 备份文件已创建: $BACKUP_FILE"

# 进入备份目录
cd "$BACKUP_DIR"

# 初始化 git（如果不存在）
if [ ! -d ".git" ]; then
    git init
    git config user.email "15051766930@163.com"
    git config user.name "franksun-0822"
    git remote add origin "https://github.com/${GITHUB_USER}/${REPO_NAME}.git" 2>/dev/null || true
fi

# 添加所有文件
git add .

# 提交
git commit -m "backup: ${DATE} ${TIME} - conversation records" 2>/dev/null || echo "无变化，跳过提交"

# 推送到 GitHub (使用 Token)
GITHUB_TOKEN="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"
git push https://oauth2:${GITHUB_TOKEN}@github.com/${GITHUB_USER}/${REPO_NAME}.git main 2>&1 || echo "推送可能需要手动确认"

echo "[$(date)] 备份完成！"
