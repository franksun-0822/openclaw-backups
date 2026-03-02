#!/bin/bash
# 使用现有GitHub仓库进行备份

REPO_URL="$1"  # 传入已有仓库地址

if [ -z "$REPO_URL" ]; then
    echo "使用方法:"
    echo "  ./backup-to-existing-repo.sh https://github.com/用户名/已有仓库名.git"
    echo ""
    echo "示例:"
    echo "  ./backup-to-existing-repo.sh https://github.com/franksun-0822/my-notes.git"
    exit 1
fi

BACKUP_DIR="/Users/sunhongliang/.openclaw/workspace/backups/conversation-repo"
GITHUB_TOKEN=$(cat ~/.openclaw/workspace/backups/.github_token 2>/dev/null)

echo "📤 推送到已有仓库: $REPO_URL"

cd "$BACKUP_DIR"

# 设置远程仓库
if [ -n "$GITHUB_TOKEN" ]; then
    # 将token嵌入URL
    REPO_URL_WITH_TOKEN=$(echo "$REPO_URL" | sed "s|https://|https://oauth2:${GITHUB_TOKEN}@|")
    git remote set-url origin "$REPO_URL_WITH_TOKEN"
else
    git remote set-url origin "$REPO_URL"
fi

# 推送
git push -u origin main

if [ $? -eq 0 ]; then
    echo "✅ 推送成功！"
else
    echo "❌ 推送失败，请检查:"
    echo "  1. 仓库地址是否正确"
    echo "  2. Token是否有权限"
    echo "  3. 网络连接是否正常"
fi
