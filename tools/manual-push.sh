#!/bin/bash
# 手动完成云端备份推送

echo "🚀 手动推送备份到GitHub"
echo "========================"
echo ""

cd ~/.openclaw/workspace/backups/conversation-repo

echo "📊 当前状态:"
echo "  • 本地提交: 已就绪 ($(git log --oneline -1 | awk '{print $1}'))"
echo "  • 远程仓库: https://github.com/franksun-0822/openclaw-backups"
echo "  • 推送内容: 记忆系统 + 配置文件（对话记录因包含Token暂排除）"
echo ""

echo "🔐 使用Token: ghp_...$(tail -c 10 ~/.openclaw/workspace/backups/.github_token)"
echo ""

echo "⬆️ 正在推送..."
git push -u origin main 2>&1

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 推送成功！"
    echo ""
    echo "📎 仓库地址: https://github.com/franksun-0822/openclaw-backups"
    echo ""
else
    echo ""
    echo "❌ 推送遇到问题"
    echo ""
    echo "可能原因:"
    echo "  • 网络连接问题"
    echo "  • Token权限不足（需要勾选'repo'权限）"
    echo "  • 仓库不存在或无法访问"
    echo ""
    echo "请检查:"
    echo "  1. Token是否有效: https://github.com/settings/tokens"
    echo "  2. 仓库是否存在: https://github.com/franksun-0822/openclaw-backups"
    echo "  3. 网络连接是否正常"
fi
