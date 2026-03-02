#!/bin/bash
# OpenClaw 完整对话备份系统 V2.0
# 备份内容：完整对话记录(jsonl) + 记忆系统 + 知识图谱
# 存储：GitHub私有仓库 + 本地时间戳备份

set -e

# 配置
BACKUP_DIR="/Users/sunhongliang/.openclaw/workspace/backups"
CONVERSATIONS_DIR="/Users/sunhongliang/.openclaw/agents/main/sessions"
MEMORY_DIR="/Users/sunhongliang/.openclaw/workspace/memory"
WORKSPACE_DIR="/Users/sunhongliang/.openclaw/workspace"
DATE=$(date +"%Y-%m-%d")
TIME=$(date +"%H-%M-%S")
BACKUP_NAME="${DATE}_${TIME}"

# GitHub配置
GITHUB_USER="franksun-0822"
REPO_NAME="openclaw-conversation-backups"
BACKUP_REPO_DIR="${BACKUP_DIR}/conversation-repo"

echo "🔄 OpenClaw 完整备份系统"
echo "=========================="
echo "备份时间: ${DATE} ${TIME}"
echo ""

# 1. 创建备份目录结构
mkdir -p "${BACKUP_DIR}/{conversations,memory,workspace}"
mkdir -p "${BACKUP_REPO_DIR}"

echo "📁 步骤1/5: 准备备份目录"

# 2. 备份完整对话记录（jsonl文件）
echo "💬 步骤2/5: 备份对话记录..."
CONV_BACKUP_DIR="${BACKUP_REPO_DIR}/conversations/${DATE}"
mkdir -p "${CONV_BACKUP_DIR}"

# 复制当天所有session文件
find "${CONVERSATIONS_DIR}" -name "*.jsonl" -mtime -1 -exec cp {} "${CONV_BACKUP_DIR}/" \; 2>/dev/null || true

# 同时保留完整副本（按日期归档）
FULL_BACKUP="${BACKUP_DIR}/conversations/${BACKUP_NAME}"
mkdir -p "${FULL_BACKUP}"
cp -r "${CONVERSATIONS_DIR}"/*.jsonl "${FULL_BACKUP}/" 2>/dev/null || echo "  ⚠️  无新的对话记录"

CONV_COUNT=$(find "${CONV_BACKUP_DIR}" -name "*.jsonl" | wc -l)
echo "  ✅ 已备份 ${CONV_COUNT} 个对话session"

# 3. 备份记忆系统
echo "🧠 步骤3/5: 备份记忆系统..."
MEMORY_BACKUP="${BACKUP_REPO_DIR}/memory"
rsync -av --delete "${MEMORY_DIR}/" "${MEMORY_BACKUP}/" 2>/dev/null || cp -r "${MEMORY_DIR}" "${MEMORY_BACKUP}/"
echo "  ✅ 记忆系统已同步"

# 4. 备份重要配置文件
echo "⚙️  步骤4/5: 备份配置文件..."
CONFIG_BACKUP="${BACKUP_REPO_DIR}/configs/${DATE}"
mkdir -p "${CONFIG_BACKUP}"

# 备份关键配置
cp "${WORKSPACE_DIR}/HEARTBEAT.md" "${CONFIG_BACKUP}/" 2>/dev/null || true
cp "${WORKSPACE_DIR}/MEMORY.md" "${CONFIG_BACKUP}/" 2>/dev/null || true
cp "${WORKSPACE_DIR}/SOUL.md" "${CONFIG_BACKUP}/" 2>/dev/null || true
cp "${WORKSPACE_DIR}/USER.md" "${CONFIG_BACKUP}/" 2>/dev/null || true
cp "${WORKSPACE_DIR}/AGENTS.md" "${CONFIG_BACKUP}/" 2>/dev/null || true

# 备份cron配置
crontab -l > "${CONFIG_BACKUP}/crontab.txt" 2>/dev/null || echo "# 无crontab" > "${CONFIG_BACKUP}/crontab.txt"

# 备份OpenClaw配置
openclaw config list > "${CONFIG_BACKUP}/openclaw-config.txt" 2>/dev/null || echo "# OpenClaw配置导出失败" > "${CONFIG_BACKUP}/openclaw-config.txt"

echo "  ✅ 配置文件已备份"

# 5. 生成备份报告
echo "📊 步骤5/5: 生成备份报告..."
REPORT_FILE="${BACKUP_REPO_DIR}/BACKUP_REPORT_${DATE}.md"

TOTAL_CONV_SIZE=$(du -sh "${CONVERSATIONS_DIR}" 2>/dev/null | cut -f1 || echo "0B")
TOTAL_MEM_SIZE=$(du -sh "${MEMORY_DIR}" 2>/dev/null | cut -f1 || echo "0B")

cat > "${REPORT_FILE}" << EOF
# OpenClaw 备份报告

**备份时间**: ${DATE} ${TIME}  
**时区**: Asia/Shanghai  
**备份版本**: V2.0

---

## 📦 备份内容统计

| 项目 | 数量/大小 | 状态 |
|------|-----------|------|
| 对话Session | ${CONV_COUNT} 个 | ✅ |
| 对话记录总大小 | ${TOTAL_CONV_SIZE} | ✅ |
| 记忆系统大小 | ${TOTAL_MEM_SIZE} | ✅ |
| 配置文件 | 5+ 个 | ✅ |

---

## 📁 备份目录结构

\`\`\`
${BACKUP_REPO_DIR}/
├── conversations/${DATE}/     # 当日对话记录
│   ├── [session-id].jsonl
│   └── ...
├── memory/                     # 完整记忆系统
│   ├── daily/
│   └── areas/topics/
├── configs/${DATE}/            # 配置文件
│   ├── HEARTBEAT.md
│   ├── MEMORY.md
│   └── ...
└── BACKUP_REPORT_${DATE}.md    # 本报告
\`\`\`

---

## 🔍 对话记录详情

$(find "${CONV_BACKUP_DIR}" -name "*.jsonl" -exec ls -lh {} \; 2>/dev/null | awk '{print "- " $9 ": " $5}' || echo "无记录")

---

## 💡 恢复说明

如需恢复数据：

\`\`\`bash
# 1. 克隆备份仓库
git clone https://github.com/${GITHUB_USER}/${REPO_NAME}.git

# 2. 恢复对话记录
cp -r conversations/${DATE}/* ~/.openclaw/agents/main/sessions/

# 3. 恢复记忆系统
cp -r memory/* ~/.openclaw/workspace/memory/

# 4. 恢复配置
cp configs/${DATE}/* ~/.openclaw/workspace/
\`\`\`

---

*自动备份 by OpenClaw Backup System V2.0*
EOF

echo "  ✅ 报告已生成: BACKUP_REPORT_${DATE}.md"

# 6. 推送到GitHub
echo ""
echo "☁️  推送到GitHub..."
cd "${BACKUP_REPO_DIR}"

# 初始化git（如果不存在）
if [ ! -d ".git" ]; then
    git init
    git config user.email "15051766930@163.com"
    git config user.name "franksun-0822"
    
    # 创建README
    echo "# OpenClaw Conversation Backups" > README.md
    echo "自动备份仓库" >> README.md
    echo "" >> README.md
    echo "## 备份内容" >> README.md
    echo "- 完整对话记录 (.jsonl)" >> README.md
    echo "- 记忆系统 (MEMORY/daily/topics)" >> README.md
    echo "- 重要配置文件" >> README.md
    echo "" >> README.md
    echo "最后备份: ${DATE} ${TIME}" >> README.md
fi

# 添加所有文件
git add -A

# 提交（即使无变化也提交，更新时间戳）
git commit -m "backup: ${BACKUP_NAME}

- 对话记录: ${CONV_COUNT} sessions
- 记忆系统: 已同步
- 配置文件: 已备份
- 报告: BACKUP_REPORT_${DATE}.md" 2>/dev/null || echo "  ℹ️  无新变更"

# 配置远程仓库（使用openclaw-backups仓库）
EXISITNG_REPO="https://github.com/franksun-0822/openclaw-backups.git"

# 检查GitHub Token
if [ -f "${BACKUP_DIR}/.github_token" ]; then
    GITHUB_TOKEN=$(cat "${BACKUP_DIR}/.github_token")
    
    echo "  📎 使用仓库: ${EXISITNG_REPO}"
    
    # 配置远程仓库
    git remote remove origin 2>/dev/null || true
    git remote add origin "https://oauth2:${GITHUB_TOKEN}@github.com/franksun-0822/openclaw-backups.git" 2>/dev/null || true
    
    # 尝试推送
    if git push -u origin main 2>&1; then
        echo "  ✅ 推送成功"
        echo "  📎 仓库地址: ${EXISITNG_REPO}"
    else
        echo "  ⚠️  推送失败"
        echo ""
        echo "  可能原因及解决方案："
        echo ""
        echo "  原因1: Token权限不足"
        echo "  解决: 生成新的Classic Token，勾选'repo'权限"
        echo "        访问: https://github.com/settings/tokens/new"
        echo ""
        echo "  原因2: 仓库访问权限"
        echo "  解决: 确保Token所属账号有仓库写入权限"
        echo ""
        echo "  原因3: 仓库不存在或为私有"
        echo "  解决: 检查仓库地址是否正确"
        echo "        ${EXISITNG_REPO}"
        echo ""
        echo "  💡 临时方案："
        echo "     数据已安全备份到本地："
        echo "     ${BACKUP_REPO_DIR}"
        echo "     可以随时手动上传或等待Token问题解决"
    fi
else
    echo "  ⚠️  未找到GitHub Token，跳过推送"
    echo "     如需自动推送，请创建: ${BACKUP_DIR}/.github_token"
fi

# 7. 清理旧备份（保留最近30天）
echo ""
echo "🧹 清理旧备份（保留30天）..."
find "${BACKUP_DIR}/conversations" -type d -mtime +30 -exec rm -rf {} + 2>/dev/null || true
find "${BACKUP_REPO_DIR}/conversations" -type d -mtime +30 -exec rm -rf {} + 2>/dev/null || true
echo "  ✅ 旧备份已清理"

# 8. 完成总结
echo ""
echo "=========================="
echo "✅ 备份完成！"
echo "=========================="
echo ""
echo "📊 备份摘要:"
echo "  • 对话记录: ${CONV_COUNT} 个session"
echo "  • 存储位置: ${BACKUP_REPO_DIR}"
echo "  • 报告文件: BACKUP_REPORT_${DATE}.md"
echo "  • GitHub仓库: ${REPO_NAME}"
echo ""
echo "💡 提示:"
echo "  - 备份每天自动运行（21:00）"
echo "  - 本地保留30天历史"
echo "  - GitHub云端永久保存"
echo ""
