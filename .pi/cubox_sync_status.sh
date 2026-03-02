#!/bin/bash
# Cubox自动同步状态检查脚本

SYNC_SCRIPT="/Users/sunhongliang/.openclaw/workspace/.pi/cubox_sync_cron.sh"
LOG_FILE="/Users/sunhongliang/.openclaw/logs/cubox_sync.log"
PLIST_PATH="/Users/sunhongliang/Library/LaunchAgents/com.openclaw.cuboxsync.plist"

echo "=========================================="
echo "📱 Cubox to Obsidian 自动同步状态"
echo "=========================================="
echo ""

# 检查同步脚本是否存在
if [ -f "$SYNC_SCRIPT" ]; then
    echo "✅ 同步脚本存在"
else
    echo "❌ 同步脚本不存在"
    exit 1
fi

# 检查Launchd配置
if [ -f "$PLIST_PATH" ]; then
    echo "✅ Launchd配置存在"
    
    # 检查是否已加载
    if launchctl list | grep -q "com.openclaw.cuboxsync"; then
        echo "✅ 自动同步已启用"
        echo ""
        echo "📅 同步时间: 每天晚上 21:00 (9点)"
    else
        echo "⚠️  配置存在但未加载"
        echo "   请运行: launchctl load $PLIST_PATH"
    fi
else
    echo "❌ Launchd配置不存在"
fi

# 检查日志文件
echo ""
echo "📝 同步日志:"
if [ -f "$LOG_FILE" ]; then
    echo "✅ 日志文件存在"
    echo ""
    echo "最近5次同步记录:"
    tail -n 30 "$LOG_FILE" 2>/dev/null | grep -E "(同步时间|同步完成|新增|成功|失败)" | tail -n 10
else
    echo "ℹ️  暂无同步日志 (将在首次自动同步后生成)"
fi

# 检查同步日志记录
SYNC_LOG="/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/.sync_log.json"
echo ""
echo "📊 同步统计:"
if [ -f "$SYNC_LOG" ]; then
    python3 -c "
import json
with open('$SYNC_LOG') as f:
    d = json.load(f)
    urls = d.get('synced_urls', [])
    print(f'✅ 已同步文章总数: {len(urls)} 篇')
    print(f'   最后同步: {d.get(\"last_sync\", \"未知\")}')
"
else
    echo "ℹ️  暂无同步记录"
fi

# 计算下次同步时间
echo ""
echo "🕐 下次自动同步:"
current_hour=$(date +%H)
if [ "$current_hour" -lt 21 ]; then
    echo "   今天晚上 21:00"
else
    echo "   明天晚上 21:00"
fi

echo ""
echo "=========================================="
echo ""
echo "📋 管理命令:"
echo "  立即手动同步:"
echo "    python3 ~/.openclaw/workspace/.pi/cubox_obsidian_sync.py"
echo ""
echo "  预览同步(不写入):"
echo "    python3 ~/.openclaw/workspace/.pi/cubox_obsidian_sync.py --preview"
echo ""
echo "  查看日志:"
echo "    tail -f ~/.openclaw/logs/cubox_cron.log"
echo ""
echo "  停止自动同步:"
echo "    launchctl unload $PLIST_PATH"
echo ""
echo "  重新启用同步:"
echo "    launchctl load $PLIST_PATH"
