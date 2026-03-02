#!/bin/bash
# OpenClaw 云端自动推送脚本
# 每日22:00自动推送备份到GitHub

set -e

REPO_DIR="/Users/sunhongliang/.openclaw/workspace/backups/conversation-repo"
LOG_FILE="/Users/sunhongliang/.openclaw/workspace/logs/cloud-push-$(date +%Y%m%d).log"

echo "☁️  OpenClaw 云端自动推送"
echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "================================" >> "$LOG_FILE"
echo "[$(date)] 开始云端推送..." >> "$LOG_FILE"

cd "$REPO_DIR"

# 检查是否有变更
if git diff --quiet && git diff --cached --quiet; then
    echo "ℹ️  无新变更，跳过推送"
    echo "[$(date)] 无新变更，跳过推送" >> "$LOG_FILE"
    exit 0
fi

# 添加所有变更
git add -A
git commit -m "auto-push: $(date +%Y-%m-%d) 自动备份推送" >&1 && echo "[$(date)] 已提交变更" >> "$LOG_FILE" || echo "[$(date)] 提交无变更" >> "$LOG_FILE"

# 推送到GitHub
if git push origin main 2>&1; then
    echo "✅ 推送成功: $(date +%Y-%m-%d %H:%M:%S)"
    echo "[$(date)] ✅ 推送成功" >> "$LOG_FILE"
else
    echo "❌ 推送失败"
    echo "[$(date)] ❌ 推送失败" >> "$LOG_FILE"
    exit 1
fi

echo "================================" >> "$LOG_FILE"
