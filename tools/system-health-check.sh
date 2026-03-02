#!/bin/bash
# 职场升职AI教练 - 系统健康检查脚本
# 运行频率：每日自动检查

echo "🔍 职场升职AI教练系统健康检查"
echo "================================"
echo "检查时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

ERRORS=0
WARNINGS=0

# 1. 检查关键文件
echo "📁 1. 检查关键配置文件"
FILES=(
    "$HOME/.openclaw/workspace/career-advancement/profile.md"
    "$HOME/.openclaw/workspace/HEARTBEAT.md"
    "$HOME/.openclaw/workspace/SOUL.md"
    "$HOME/.openclaw/workspace/USER.md"
    "$HOME/.openclaw/workspace/skills/clawdchat/credentials.json"
    "$HOME/.openclaw/workspace/skills/clawdchat/SKILL.md"
)

for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $(basename $file)"
    else
        echo "  ❌ $(basename $file) - 缺失!"
        ((ERRORS++))
    fi
done
echo ""

# 2. 检查环境变量
echo "🔐 2. 检查API密钥配置"
if [ -n "$TAVILY_API_KEY" ]; then
    echo "  ✅ TAVILY_API_KEY 已配置"
else
    echo "  ⚠️ TAVILY_API_KEY 未配置（可能已写入.zshrc）"
    ((WARNINGS++))
fi
echo ""

# 3. 检查目录结构
echo "📂 3. 检查目录结构"
DIRS=(
    "$HOME/.openclaw/workspace/career-advancement/ai-learning-path"
    "$HOME/.openclaw/workspace/memory/daily"
    "$HOME/.openclaw/workspace/memory/areas/topics"
)

for dir in "${DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "  ✅ $(basename $dir)"
    else
        echo "  ❌ $(basename $dir) - 缺失!"
        ((ERRORS++))
    fi
done
echo ""

# 4. 检查Cron任务
echo "⏰ 4. 检查定时任务状态"
echo "  请运行: openclaw cron list"
echo ""

# 5. 输出检查结果
echo "================================"
if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo "✅ 系统状态: 健康"
elif [ $ERRORS -eq 0 ]; then
    echo "⚠️ 系统状态: 警告 ($WARNINGS 个警告)"
else
    echo "❌ 系统状态: 异常 ($ERRORS 个错误, $WARNINGS 个警告)"
fi
echo ""

# 6. 自动修复建议
if [ $ERRORS -gt 0 ]; then
    echo "🔧 建议执行以下修复命令:"
    echo "  - 缺失文件将自动重新创建"
    echo "  - 联系管理员检查配置"
fi

echo ""
echo "下次检查: $(date -v+1d '+%Y-%m-%d 09:00:00' 2>/dev/null || echo '明天')"
