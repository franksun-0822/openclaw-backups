#!/bin/bash
# smart-retry-clawhub.sh - 智能重试安装ClawHub Skills
# 使用指数退避策略，避免频繁触发速率限制

set -e

LOG_FILE="/Users/sunhongliang/.openclaw/workspace/logs/clawhub-smart-retry.log"
STATE_FILE="/Users/sunhongliang/.openclaw/workspace/logs/clawhub-retry-state.json"
mkdir -p "$(dirname $LOG_FILE)"

# Skills列表 (按优先级排序)
SKILLS=("prompt-injection-guard" "memory-hygiene" "tavily-search" "openclaw-acp-channel-skill")
WORKSPACE="/Users/sunhongliang/.openclaw/workspace"

# 读取状态
if [ -f "$STATE_FILE" ]; then
    LAST_RUN=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('last_run',0))" 2>/dev/null || echo 0)
    FAIL_COUNT=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('fail_count',0))" 2>/dev/null || echo 0)
else
    LAST_RUN=0
    FAIL_COUNT=0
fi

CURRENT_TIME=$(date +%s)
TIME_SINCE_LAST=$((CURRENT_TIME - LAST_RUN))

echo "🦞 ClawHub 智能重试安装"
echo "========================"
echo "当前时间: $(date)"
echo "上次运行: $(if [ $LAST_RUN -gt 0 ]; then date -r $LAST_RUN; else '从未'; fi)"
echo "距离上次: $((TIME_SINCE_LAST / 60)) 分钟"
echo "连续失败: $FAIL_COUNT 次"
echo ""

# 智能间隔策略
# 根据连续失败次数调整间隔
if [ $FAIL_COUNT -lt 3 ]; then
    MIN_INTERVAL=3600  # 1小时
elif [ $FAIL_COUNT -lt 6 ]; then
    MIN_INTERVAL=7200  # 2小时
elif [ $FAIL_COUNT -lt 10 ]; then
    MIN_INTERVAL=14400 # 4小时
else
    MIN_INTERVAL=28800 # 8小时
fi

echo "建议间隔: $((MIN_INTERVAL / 3600)) 小时"
echo ""

# 检查是否满足间隔要求
if [ $TIME_SINCE_LAST -lt $MIN_INTERVAL ]; then
    WAIT_TIME=$((MIN_INTERVAL - TIME_SINCE_LAST))
    echo "⏳ 距离上次运行太近"
    echo "需要等待: $((WAIT_TIME / 60)) 分钟"
    echo "建议时间: $(date -v+${WAIT_TIME}S '+%H:%M:%S')"
    echo ""
    echo "💡 策略: 指数退避 - 连续失败${FAIL_COUNT}次，间隔调整为$((MIN_INTERVAL/3600))小时"
    exit 0
fi

echo "✅ 满足运行条件，开始安装..."
echo ""

# 尝试安装
INSTALLED_COUNT=0
FAILED_COUNT=0

for skill in "${SKILLS[@]}"; do
    # 检查是否已安装
    if [ -d "$WORKSPACE/skills/$skill/.clawhub" ]; then
        echo "✅ $skill 已安装，跳过"
        continue
    fi
    
    echo "📦 尝试安装: $skill"
    echo "[$(date)] $skill: 开始" >> "$LOG_FILE"
    
    if cd "$WORKSPACE" && clawhub install "$skill" --dir skills 2>&1 | tee -a "$LOG_FILE"; then
        echo "✅ $skill 安装成功!"
        echo "[$(date)] $skill: 成功" >> "$LOG_FILE"
        INSTALLED_COUNT=$((INSTALLED_COUNT + 1))
        # 成功后重置失败计数
        FAIL_COUNT=0
        # 成功后等待较长时间再试下一个
        if [ "$skill" != "${SKILLS[-1]}" ]; then
            echo "⏳ 等待10分钟后安装下一个..."
            sleep 600
        fi
    else
        echo "❌ $skill 安装失败"
        echo "[$(date)] $skill: 失败" >> "$LOG_FILE"
        FAILED_COUNT=$((FAILED_COUNT + 1))
        FAIL_COUNT=$((FAIL_COUNT + 1))
        # 失败后增加间隔
        if [ "$skill" != "${SKILLS[-1]}" ]; then
            WAIT=$((300 + FAIL_COUNT * 60))
            echo "⏳ 等待$((WAIT/60))分钟后重试..."
            sleep $WAIT
        fi
    fi
    echo ""
done

# 保存状态
python3 << PYCODE
import json
import time

data = {
    "last_run": $CURRENT_TIME,
    "fail_count": $FAIL_COUNT,
    "installed_count": $INSTALLED_COUNT,
    "failed_count": $FAILED_COUNT,
    "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")
}

with open("$STATE_FILE", "w") as f:
    json.dump(data, f, indent=2)
PYCODE

echo ""
echo "🎉 智能重试完成"
echo "==============="
echo "成功安装: $INSTALLED_COUNT 个"
echo "安装失败: $FAILED_COUNT 个"
echo "当前失败计数: $FAIL_COUNT 次"
echo "下次建议间隔: $((MIN_INTERVAL / 3600)) 小时"
echo ""

if [ $FAILED_COUNT -gt 0 ]; then
    echo "💡 提示:"
    echo "   - 连续失败${FAIL_COUNT}次，已自动增加重试间隔"
    echo "   - 建议明天早上再试"
    echo "   - 或考虑使用替代方案"
fi
