#!/bin/bash
# Cubox to Obsidian 定时同步脚本
# 可添加到 crontab 实现自动同步

SYNC_SCRIPT="/Users/sunhongliang/.openclaw/workspace/.pi/cubox_obsidian_sync.py"
LOG_FILE="/Users/sunhongliang/.openclaw/logs/cubox_sync.log"

# 创建日志目录
mkdir -p "$(dirname "$LOG_FILE")"

echo "========================================" >> "$LOG_FILE"
echo "🕐 同步时间: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "========================================" >> "$LOG_FILE"

# 执行同步
python3 "$SYNC_SCRIPT" >> "$LOG_FILE" 2>&1

# 检查同步结果
if [ $? -eq 0 ]; then
    echo "✅ 同步成功完成" >> "$LOG_FILE"
else
    echo "❌ 同步失败" >> "$LOG_FILE"
fi

echo "" >> "$LOG_FILE"

# 保留最近30天日志
tail -n 1000 "$LOG_FILE" > "$LOG_FILE.tmp" && mv "$LOG_FILE.tmp" "$LOG_FILE"
