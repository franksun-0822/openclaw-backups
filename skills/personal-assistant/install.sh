#!/bin/bash
# 招财个人助理 - 安装配置脚本

echo "🐾 招财个人助理安装程序"
echo "========================"
echo ""

# 检查目录
SKILL_DIR="$HOME/.openclaw/workspace/skills/personal-assistant"
if [ ! -d "$SKILL_DIR" ]; then
    echo "❌ 技能目录不存在: $SKILL_DIR"
    exit 1
fi

cd "$SKILL_DIR"

# 检查依赖
echo "📦 检查依赖..."
python3 -c "import sqlite3" 2>/dev/null || echo "⚠️ 警告: sqlite3 模块不可用"
echo "✅ 依赖检查完成"
echo ""

# 创建配置文件
echo "⚙️  创建配置文件..."
CONFIG_FILE="$HOME/.openclaw/workspace/personal-assistant-config.json"

if [ ! -f "$CONFIG_FILE" ]; then
    cat > "$CONFIG_FILE" << 'EOF'
{
  "user_id": "your_feishu_user_id",
  "user_name": "主人",
  "daily_push_time": "09:00",
  "enabled_features": ["search", "note", "reminder", "summary", "qa"],
  "reminders": []
}
EOF
    echo "✅ 配置文件已创建: $CONFIG_FILE"
    echo "⚠️  请编辑配置文件，设置你的飞书用户ID"
else
    echo "✅ 配置文件已存在"
fi
echo ""

# 检查 Cubox 数据库
echo "📚 检查 Cubox 数据库..."
CUBOX_DB="$HOME/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite"
if [ -f "$CUBOX_DB" ]; then
    echo "✅ Cubox 数据库已找到"
    # 测试查询
    python3 -c "
import sqlite3
try:
    conn = sqlite3.connect('$CUBOX_DB')
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM ZBOOKMARK')
    count = cursor.fetchone()[0]
    print(f'✅ 数据库连接正常，共有 {count} 篇文章')
    conn.close()
except Exception as e:
    print(f'❌ 数据库连接失败: {e}')
"
else
    echo "⚠️  Cubox 数据库未找到，请确认 Cubox 已安装并登录"
fi
echo ""

# 检查 Obsidian 目录
echo "📝 检查 Obsidian 目录..."
OBSIDIAN_DIR="$HOME/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
if [ -d "$OBSIDIAN_DIR" ]; then
    echo "✅ Obsidian 知识库已找到"
else
    echo "⚠️  Obsidian 知识库未找到，请确认 iCloud 已同步"
    echo "   预期路径: $OBSIDIAN_DIR"
fi
echo ""

# 测试运行
echo "🧪 测试运行..."
echo ""
echo "测试1: 帮助命令"
python3 personal_assistant.py "帮助" | head -20
echo ""

# 创建快捷方式
echo "🔗 创建快捷方式..."
ALIAS_LINE='alias 招财="$HOME/.openclaw/workspace/skills/personal-assistant/run.sh"'
SHELL_RC="$HOME/.zshrc"
if [ -f "$HOME/.bashrc" ]; then
    SHELL_RC="$HOME/.bashrc"
fi

if ! grep -q "alias 招财" "$SHELL_RC" 2>/dev/null; then
    echo "" >> "$SHELL_RC"
    echo "# 招财个人助理" >> "$SHELL_RC"
    echo "$ALIAS_LINE" >> "$SHELL_RC"
    echo "✅ 快捷方式已添加到 $SHELL_RC"
    echo "   运行 'source $SHELL_RC' 生效，之后可直接使用 '招财' 命令"
else
    echo "✅ 快捷方式已存在"
fi
echo ""

# 配置 Cron 定时任务（日报推送）
echo "⏰ 配置定时任务..."
echo "   日报推送时间: 09:00"
echo "   如需修改，请编辑配置文件"
echo ""

# 输出配置指南
echo "📋 配置指南"
echo "==========="
echo ""
echo "1. 编辑配置文件:"
echo "   nano $CONFIG_FILE"
echo ""
echo "2. 修改以下内容:"
echo "   - user_id: 你的飞书用户ID"
echo "   - user_name: 你的名字"
echo "   - daily_push_time: 日报推送时间"
echo ""
echo "3. 获取飞书用户ID:"
echo "   - 在飞书中给自己发一条消息"
echo "   - 查看 OpenClaw 日志中的 sender_id"
echo ""
echo "4. 测试运行:"
echo "   ./run.sh '搜 OpenClaw'"
echo "   ./run.sh '记 测试笔记'"
echo "   ./run.sh '总结'"
echo ""
echo "5. 集成到 OpenClaw:"
echo "   将 feishu_handler.py 配置为飞书消息处理器"
echo ""

# 检查 OpenClaw 配置
echo "🔍 检查 OpenClaw 配置..."
OPENCLAW_CONFIG="$HOME/.openclaw/openclaw.json"
if [ -f "$OPENCLAW_CONFIG" ]; then
    if grep -q "feishu" "$OPENCLAW_CONFIG"; then
        echo "✅ 飞书通道已配置"
    else
        echo "⚠️  飞书通道未配置，请参考文档配置"
    fi
else
    echo "⚠️  OpenClaw 配置文件未找到"
fi
echo ""

echo "🎉 安装完成！"
echo ""
echo "快速开始:"
echo "  cd $SKILL_DIR"
echo "  ./run.sh --interactive"
echo ""
echo "或者重启终端后使用:"
echo "  招财 帮助"
