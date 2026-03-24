#!/bin/bash
# 云端自动推送脚本 - 自动同步工作区到 GitHub

set -e

WORKSPACE_DIR="/Users/sunhongliang/.openclaw/workspace"
LOG_FILE="$WORKSPACE_DIR/logs/cloud-push.log"

# 确保日志目录存在
mkdir -p "$WORKSPACE_DIR/logs"

# 记录开始时间
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始云端自动推送..." >> "$LOG_FILE"

cd "$WORKSPACE_DIR"

# 检查是否有变更
if [ -z "$(git status --short)" ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 没有需要推送的变更" >> "$LOG_FILE"
    exit 0
fi

# 添加所有变更
git add -A
echo "[$(date '+%Y-%m-%d %H:%M:%S')] 已添加变更文件" >> "$LOG_FILE"

# 提交变更
COMMIT_MSG="[auto] 云端自动同步 - $(date '+%Y-%m-%d %H:%M')"
git commit -m "$COMMIT_MSG" >> "$LOG_FILE" 2>&1

# 推送到远程
git push origin main >> "$LOG_FILE" 2>&1

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 推送完成！" >> "$LOG_FILE"
exit 0
