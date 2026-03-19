#!/bin/bash
# check-kimi-health.sh - Kimi API 健康监控脚本
# 部署: 添加到 crontab，每小时运行一次

LOG_FILE="$HOME/.openclaw/logs/gateway.err.log"
DATE=$(date +%Y-%m-%d)
ERROR_PATTERN="Unexpected event order"
THRESHOLD=5

# 检查今日错误次数
ERROR_COUNT=$(grep "$DATE" "$LOG_FILE" 2>/dev/null | grep -c "$ERROR_PATTERN" || echo 0)

if [ "$ERROR_COUNT" -gt "$THRESHOLD" ]; then
  echo "[$(date)] ⚠️ Kimi API 流式错误超过阈值: $ERROR_COUNT 次"
  
  # 生成详细报告
  REPORT="Kimi API 健康告警

📊 统计时间: $DATE
⚠️ 错误次数: $ERROR_COUNT 次
🔴 阈值: $THRESHOLD 次

最近错误:
$(grep "$DATE" "$LOG_FILE" | grep "$ERROR_PATTERN" | tail -5)

建议操作:
1. 检查 Kimi API 状态
2. 考虑临时切换备用模型
3. 关注 OpenClaw 官方更新
"

  # 如有通知渠道，可在此添加
  # echo "$REPORT" | openclaw message send --channel feishu
  
  echo "$REPORT"
else
  echo "[$(date)] ✅ Kimi API 健康正常 (错误: $ERROR_COUNT 次)"
fi
