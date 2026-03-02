#!/bin/bash
# 设置 Cubox 自动同步

echo "========================================"
echo "📱 Cubox to Obsidian 自动同步设置"
echo "========================================"
echo ""

SYNC_SCRIPT="/Users/sunhongliang/.openclaw/workspace/.pi/cubox_sync_cron.sh"

# 检查 crontab 是否已配置
if crontab -l 2>/dev/null | grep -q "cubox_sync_cron"; then
    echo "✅ 自动同步已配置"
    echo ""
    echo "当前同步频率:"
    crontab -l | grep "cubox_sync_cron"
else
    echo "🔄 配置自动同步..."
    echo ""
    echo "请选择同步频率:"
    echo "1) 每小时同步一次"
    echo "2) 每4小时同步一次"
    echo "3) 每天同步一次 (早上8点)"
    echo "4) 手动同步 (不设置自动)"
    echo ""
    
    read -p "请输入选项 (1-4): " choice
    
    case $choice in
        1)
            # 每小时
            (crontab -l 2>/dev/null; echo "0 * * * * /bin/bash $SYNC_SCRIPT") | crontab -
            echo "✅ 已设置: 每小时同步一次"
            ;;
        2)
            # 每4小时
            (crontab -l 2>/dev/null; echo "0 */4 * * * /bin/bash $SYNC_SCRIPT") | crontab -
            echo "✅ 已设置: 每4小时同步一次"
            ;;
        3)
            # 每天8点
            (crontab -l 2>/dev/null; echo "0 8 * * * /bin/bash $SYNC_SCRIPT") | crontab -
            echo "✅ 已设置: 每天早上8点同步"
            ;;
        4)
            echo "ℹ️  已跳过自动同步设置"
            echo "   你可以随时手动运行: cubox-sync"
            ;;
        *)
            echo "❌ 无效选项"
            exit 1
            ;;
    esac
fi

echo ""
echo "========================================"
echo "📋 同步配置信息"
echo "========================================"
echo ""
echo "同步脚本: $SYNC_SCRIPT"
echo "日志文件: /Users/sunhongliang/.openclaw/logs/cubox_sync.log"
echo ""
echo "手动同步命令:"
echo "  python3 /Users/sunhongliang/.openclaw/workspace/.pi/cubox_obsidian_sync.py"
echo ""
echo "预览同步（不写入）:"
echo "  python3 /Users/sunhongliang/.openclaw/workspace/.pi/cubox_obsidian_sync.py --preview"
echo ""

# 显示下次同步时间
if crontab -l 2>/dev/null | grep -q "cubox_sync_cron"; then
    echo "⏰ 下次同步时间:"
    crontab -l | grep "cubox_sync_cron"
fi

echo ""
echo "✅ 配置完成!"
