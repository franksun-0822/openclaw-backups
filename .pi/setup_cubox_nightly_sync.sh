#!/bin/bash
# 设置每天晚上9点自动同步Cubox文章
# 使用macOS launchd

echo "=========================================="
echo "📱 Cubox 自动同步设置"
echo "=========================================="
echo ""

# 确保日志目录存在
mkdir -p /Users/sunhongliang/.openclaw/logs

# 创建Plist文件用于launchd（macOS推荐方式）
PLIST_PATH="/Users/sunhongliang/Library/LaunchAgents/com.openclaw.cuboxsync.plist"

mkdir -p "$(dirname "$PLIST_PATH")"

cat > "$PLIST_PATH" <> PLISTEOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.openclaw.cuboxsync</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>/Users/sunhongliang/.openclaw/workspace/.pi/cubox_sync_cron.sh</string>
    </array>
    
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>21</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    
    <key>StandardOutPath</key>
    <string>/Users/sunhongliang/.openclaw/logs/cubox_cron.log</string>
    
    <key>StandardErrorPath</key>
    <string>/Users/sunhongliang/.openclaw/logs/cubox_cron_error.log</string>
    
    <key>RunAtLoad</key>
    <false/>
</dict>
</plist>
PLISTEOF

echo "✅ Plist文件已创建: $PLIST_PATH"

# 加载plist
launchctl unload "$PLIST_PATH" 2>/dev/null
launchctl load "$PLIST_PATH" 2>/dev/null

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 自动同步已启用"
    echo ""
    echo "📅 同步时间: 每天晚上 21:00 (9点)"
    echo "📝 日志文件: /Users/sunhongliang/.openclaw/logs/cubox_cron.log"
    echo "❌ 错误日志: /Users/sunhongliang/.openclaw/logs/cubox_cron_error.log"
    echo ""
    echo "📋 管理命令:"
    echo "  查看状态: launchctl list | grep cuboxsync"
    echo "  手动运行: launchctl start com.openclaw.cuboxsync"
    echo "  停止同步: launchctl unload $PLIST_PATH"
    echo "  重新加载: launchctl unload $PLIST_PATH && launchctl load $PLIST_PATH"
else
    echo ""
    echo "⚠️  自动加载失败，请手动运行以下命令:"
    echo "  launchctl load $PLIST_PATH"
fi

echo ""
echo "=========================================="
echo ""
echo "🔍 当前同步配置:"
echo "  - 源: Cubox收藏"
echo "  - 目标: Obsidian (Cubox 导入/🤖 智能分类)"
echo "  - 时间: 每天 21:00"
echo "  - 去重: ✅ URL哈希去重"
echo "  - 分类: ✅ 精确匹配到现有主题"
echo "  - 其他类别: ❌ 无"
echo ""
