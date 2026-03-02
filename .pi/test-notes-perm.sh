#!/bin/bash
# 备忘录权限测试和引导脚本

echo "========================================"
echo "📝 Apple 备忘录权限测试"
echo "========================================"
echo ""

echo "正在测试备忘录访问权限..."
echo ""

# 尝试简单的 AppleScript
echo "步骤 1: 检查备忘录应用..."
if osascript -e 'tell application "System Events" to return name of first application process whose name is "Notes"' 2>/dev/null | grep -q "Notes"; then
    echo "✅ 备忘录应用正在运行"
else
    echo "ℹ️  备忘录应用未运行，将自动启动"
fi

echo ""
echo "步骤 2: 尝试访问备忘录..."

# 尝试创建一个测试备忘录
result=$(osascript << 'EOF' 2>&1
try
    tell application "Notes"
        activate
        delay 1
        make new note with properties {name:"ClawNotes 测试", body:"这是 ClawNotes 自动化工具的测试备忘录。\n\n如果看到这条消息，说明权限配置正确！"}
        return "✅ 权限测试成功！已创建测试备忘录。"
    end tell
on error errMsg
    return "❌ 权限测试失败: " & errMsg
end try
EOF
)

echo "$result"
echo ""

if echo "$result" | grep -q "成功"; then
    echo "========================================"
    echo "🎉 备忘录权限配置成功！"
    echo "========================================"
    echo ""
    echo "现在可以使用以下命令:"
    echo ""
    echo "  列出备忘录:"
    echo "    ~/.openclaw/workspace/.pi/clawnotes list"
    echo ""
    echo "  创建备忘录:"
    echo "    ~/.openclaw/workspace/.pi/clawnotes create \"标题\" \"内容\""
    echo ""
    echo "  Python API:"
    echo "    python3 ~/.openclaw/workspace/.pi/clawnotes.py list"
    echo ""
else
    echo "========================================"
    echo "⚠️  需要权限授权"
    echo "========================================"
    echo ""
    echo "如果看到权限提示，请点击'允许'或'好'。"
    echo ""
    echo "手动授权步骤:"
    echo "1. 打开 系统设置 > 隐私与安全性 > 自动化"
    echo "2. 找到 Terminal (或 iTerm)"
    echo "3. 勾选 '备忘录' (Notes)"
    echo ""
    echo "或者:"
    echo "1. 手动打开备忘录应用"
    echo "2. 运行测试脚本时会弹出权限提示"
    echo "3. 点击'允许'"
fi
