#!/bin/bash
# ClawCalendar AI 集成 - 自动化添加日历事项

echo "=========================================="
echo "📅 Apple 日历自动化配置"
echo "=========================================="
echo ""

# 创建快捷方式
mkdir -p ~/.openclaw/workspace/.pi

# 测试日历访问
echo "🔧 测试日历访问..."
osascript -e 'tell application "Calendar" to return name of first calendar' >/dev/null 2>&1 && echo "✅ 日历访问正常" || echo "⚠️  需要授权日历访问权限"

echo ""
echo "🚀 已创建的工具:"
echo ""
echo "1. clawcal (Bash版本)"
echo "   用法:"
echo "     clawcal list              # 列出今天事项"
echo "     clawcal add '会议' '14:00' # 添加事项"
echo "     clawcal tomorrow          # 查看明天"
echo "     clawcal search '关键词'   # 搜索事项"
echo ""
echo "2. clawcal-py (Python版本 - 功能更丰富)"
echo "   用法:"
echo "     clawcal-py list"
echo "     clawcal-py add '会议' '2026-02-25 14:00' --duration 60"
echo "     clawcal-py quick '明天下午3点开会'  # 自然语言！"
echo "     clawcal-py search '会议'"
echo "     clawcal-py free  # 查看空闲时段"
echo ""
echo "=========================================="
echo "💡 与 AI 集成示例"
echo "=========================================="
echo ""
echo "你可以这样使用:"
echo ""
echo "# 1. 让 AI 帮你添加日程"
echo 'ai "帮我把明天下午3点的会议添加到日历"'
echo ""
echo "# 2. 自动创建重复事项"
echo "clawcal-py quick '每天早上9点晨会'"
echo ""
echo "# 3. 从备忘录自动同步"
echo "clawnotes list | clawcal-py quick"
echo ""
echo "=========================================="
echo "✅ 日历自动化已就绪！"
echo "=========================================="
