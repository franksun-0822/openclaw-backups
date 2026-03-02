#!/bin/bash
# auto-update-skills.sh - 自动更新已安装的 ClawHub Skills

LOG_FILE="/Users/sunhongliang/.openclaw/workspace/logs/skills-update.log"
mkdir -p "$(dirname $LOG_FILE)"

echo "[$(date)] 开始检查 Skills 更新..." | tee -a $LOG_FILE

cd /Users/sunhongliang/.openclaw/workspace

# 获取已安装的 Skills 列表
INSTALLED_SKILLS=$(clawhub list 2>/dev/null | grep -v "^Collections" | awk '{print $1}' | grep -v "^$")

if [ -z "$INSTALLED_SKILLS" ]; then
    echo "[$(date)] 没有已安装的 Skills" | tee -a $LOG_FILE
    exit 0
fi

echo "[$(date)] 发现以下已安装 Skills:" | tee -a $LOG_FILE
echo "$INSTALLED_SKILLS" | tee -a $LOG_FILE

# 尝试更新所有 Skills
echo "[$(date)] 开始更新..." | tee -a $LOG_FILE
clawhub update 2>&1 | tee -a $LOG_FILE

if [ $? -eq 0 ]; then
    echo "[$(date)] ✅ Skills 更新完成" | tee -a $LOG_FILE
else
    echo "[$(date)] ⚠️ 更新可能遇到问题 (可能是速率限制或无可用更新)" | tee -a $LOG_FILE
fi

# 记录当前安装的 Skills 版本
echo "[$(date)] 当前 Skills 状态:" | tee -a $LOG_FILE
clawhub list 2>&1 | tee -a $LOG_FILE

echo "[$(date)] 更新检查完成" | tee -a $LOG_FILE
echo "---" | tee -a $LOG_FILE
