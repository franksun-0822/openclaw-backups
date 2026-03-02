#!/bin/bash
# batch-install-skills.sh - 自动分批安装ClawHub Skills
# 每隔5分钟尝试安装一个Skill，避免速率限制

set -e

SKILLS=("prompt-injection-guard" "memory-hygiene" "tavily-search" "openclaw-acp-channel-skill")
WORKSPACE="/Users/sunhongliang/.openclaw/workspace"
LOG_FILE="$WORKSPACE/logs/batch-install.log"

mkdir -p "$WORKSPACE/logs"

echo "🚀 自动分批安装ClawHub Skills"
echo "=============================="
echo "开始时间: $(date)"
echo "需要安装: ${#SKILLS[@]} 个Skills"
echo "间隔时间: 5分钟"
echo ""

for skill in "${SKILLS[@]}"; do
    # 检查是否已安装
    if [ -d "$WORKSPACE/skills/$skill/.clawhub" ]; then
        echo "✅ $skill 已安装，跳过"
        echo "[$(date)] $skill: 已安装" >> "$LOG_FILE"
        continue
    fi
    
    echo "📦 尝试安装: $skill"
    echo "[$(date)] $skill: 开始安装" >> "$LOG_FILE"
    
    # 尝试安装
    if cd "$WORKSPACE" && clawhub install "$skill" --dir skills 2>&1 | tee -a "$LOG_FILE"; then
        echo "✅ $skill 安装成功!"
        echo "[$(date)] $skill: 成功" >> "$LOG_FILE"
    else
        echo "❌ $skill 安装失败 (可能速率限制)"
        echo "[$(date)] $skill: 失败" >> "$LOG_FILE"
    fi
    
    # 如果不是最后一个，等待5分钟
    if [ "$skill" != "openclaw-acp-channel-skill" ]; then
        echo ""
        echo "⏳ 等待5分钟后继续..."
        echo "下次尝试: $(date -v+5M '+%H:%M:%S')"
        echo ""
        sleep 300  # 5分钟 = 300秒
    fi
done

echo ""
echo "🎉 分批安装完成!"
echo "完成时间: $(date)"
echo "日志文件: $LOG_FILE"
echo ""

# 显示安装结果
echo "安装结果汇总:"
echo "=============="
for skill in "${SKILLS[@]}"; do
    if [ -d "$WORKSPACE/skills/$skill/.clawhub" ]; then
        echo "✅ $skill"
    else
        echo "❌ $skill"
    fi
done
