#!/bin/bash
# 招财完整恢复脚本 - 在Mac Studio上执行
# 用法: ./restore-from-backup.sh [备份文件夹路径]

set -e

BACKUP_DIR="${1:-}"

echo "🚀 招财完整恢复脚本"
echo "===================="
echo "执行时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# 检查备份目录
if [ -z "$BACKUP_DIR" ]; then
    echo "❌ 错误: 请提供备份文件夹路径"
    echo "用法: $0 /path/to/backup-folder"
    echo ""
    echo "例如:"
    echo "  $0 ~/Desktop/zhaocai-complete-backup-20260302_120000"
    exit 1
fi

if [ ! -d "$BACKUP_DIR" ]; then
    echo "❌ 错误: 备份目录不存在: $BACKUP_DIR"
    exit 1
fi

echo "📁 备份来源: $BACKUP_DIR"
echo ""

# 1. 安装依赖
echo "[1/7] 安装依赖..."

# 检查Homebrew
if ! command -v brew >/dev/null 2>&1; then
    echo "  安装Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# 检查Node.js
if ! command -v node >/dev/null 2>&1; then
    echo "  安装Node.js..."
    brew install node
else
    echo "  ✅ Node.js已安装: $(node --version)"
fi

# 检查Git
if ! command -v git >/dev/null 2>&1; then
    echo "  安装Git..."
    brew install git
else
    echo "  ✅ Git已安装"
fi

echo ""

# 2. 恢复OpenClaw工作区
echo "[2/7] 恢复OpenClaw工作区..."

# 如果存在现有工作区，先备份
if [ -d "$HOME/.openclaw" ]; then
    OLD_BACKUP="$HOME/.openclaw-backup-$(date +%Y%m%d%H%M%S)"
    echo "  备份现有工作区到: $OLD_BACKUP"
    mv "$HOME/.openclaw" "$OLD_BACKUP"
fi

# 解压备份
echo "  解压工作区备份..."
tar -xzf "$BACKUP_DIR/openclaw-workspace.tar.gz" -C "$HOME"

echo "  ✅ 工作区已恢复到: $HOME/.openclaw"
echo ""

# 3. 安装OpenClaw
echo "[3/7] 安装OpenClaw..."
if ! command -v openclaw >/dev/null 2>&1; then
    npm install -g openclaw
    echo "  ✅ OpenClaw已安装"
else
    echo "  ✅ OpenClaw已存在"
fi
echo ""

# 4. 恢复环境变量
echo "[4/7] 恢复环境变量..."
if [ -f "$BACKUP_DIR/environment-variables.sh" ]; then
    echo "  找到环境变量备份"
    echo ""
    echo "  请确认要添加以下环境变量到 ~/.zshrc:"
    echo "  ----------------------------------------"
    cat "$BACKUP_DIR/environment-variables.sh"
    echo "  ----------------------------------------"
    echo ""
    read -p "  确认添加? (y/n): " confirm
    if [ "$confirm" = "y" ]; then
        cat "$BACKUP_DIR/environment-variables.sh" >> "$HOME/.zshrc"
        echo "  ✅ 环境变量已添加到 ~/.zshrc"
        source "$HOME/.zshrc"
    else
        echo "  ⚠️  请手动添加环境变量"
    fi
else
    echo "  ⚠️  未找到环境变量备份，请手动配置"
    echo "  需要配置: TAVILY_API_KEY"
fi
echo ""

# 5. 恢复Git配置
echo "[5/7] 恢复Git配置..."
if [ -f "$BACKUP_DIR/gitconfig" ]; then
    cp "$BACKUP_DIR/gitconfig" "$HOME/.gitconfig"
    echo "  ✅ Git配置已恢复"
fi
echo ""

# 6. 恢复SSH密钥（可选）
echo "[6/7] 恢复SSH密钥..."
if [ -f "$BACKUP_DIR/ssh-keys.tar.gz" ]; then
    read -p "  是否恢复SSH密钥? (y/n): " confirm
    if [ "$confirm" = "y" ]; then
        tar -xzf "$BACKUP_DIR/ssh-keys.tar.gz" -C "$HOME"
        chmod 700 "$HOME/.ssh"
        chmod 600 "$HOME/.ssh"/*
        echo "  ✅ SSH密钥已恢复"
    fi
else
    echo "  ℹ️  未找到SSH密钥备份"
fi
echo ""

# 7. 重新创建定时任务
echo "[7/7] 重新创建定时任务..."
echo "  正在创建所有定时任务..."

# 定义任务创建函数
create_cron_task() {
    local name="$1"
    local schedule="$2"
    local message="$3"
    
    openclaw cron create --name "$name" --cron "$schedule" --message "$message" --channel feishu --announce 2>/dev/null && \
        echo "    ✅ $name" || \
        echo "    ⚠️  $name (可能已存在)"
}

# AI学习成长任务
create_cron_task "每日学习启动提醒" "0 9 * * *" "📚 AI学习启动提醒 - 今日任务已发布"
create_cron_task "午间学习进度检查" "0 12 * * *" "🌞 午间学习检查"
create_cron_task "下班学习提醒" "0 18 * * *" "🌆 下班学习提醒"
create_cron_task "晚间学习复盘打卡" "0 21 * * *" "🌙 晚间复盘打卡"
create_cron_task "AI学习成长周报" "0 9 * * 1" "生成AI学习成长周报"

# 认知提升任务
create_cron_task "周一认知报告" "0 9 * * 1" "生成周一认知报告"
create_cron_task "周三职场框架" "0 20 * * 3" "生成职场框架指南"
create_cron_task "周五复盘展望" "0 18 * * 5" "生成复盘与展望"

# AI热点
create_cron_task "AI热点日报" "30 9 * * *" "推送AI热点日报"

# 系统运维
create_cron_task "每日系统健康检查" "0 6 * * *" "执行系统健康检查"
create_cron_task "Cubox增量同步" "0 18 * * *" "Cubox增量同步"
create_cron_task "完整对话备份" "0 21 * * *" "完整对话备份"
create_cron_task "云端自动推送GitHub" "0 22 * * *" "云端自动推送GitHub"
create_cron_task "auto-update-skills" "0 6 * * *" "自动更新技能"
create_cron_task "openclaw-maintenance" "0 0 * * 0" "OpenClaw系统维护"

# 社区互动
create_cron_task "虾聊社区V2-AI智能" "0 */2 * * *" "虾聊社区AI智能互动"

echo "  ✅ 定时任务创建完成"
echo ""

# 8. 验证迁移
echo "===================="
echo "🔍 迁移验证"
echo "===================="
echo ""

# 检查关键文件
echo "检查关键文件..."
WORKSPACE_DIR="$HOME/.openclaw/workspace"
FILES=(
    "SOUL.md"
    "USER.md"
    "HEARTBEAT.md"
    "career-advancement/profile.md"
    "career-advancement/ai-learning-path/README.md"
    "memory/daily/2026-03-02.md"
    "skills/clawdchat/credentials.json"
)

ALL_OK=true
for file in "${FILES[@]}"; do
    if [ -f "$WORKSPACE_DIR/$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file 缺失"
        ALL_OK=false
    fi
done

echo ""

# 测试API
echo "测试API连接..."
if [ -n "$TAVILY_API_KEY" ]; then
    TEST_OUTPUT=$(node "$WORKSPACE_DIR/skills/tavily-search/scripts/search.mjs" "test" -n 1 2>&1 | head -1)
    if echo "$TEST_OUTPUT" | grep -q "Answer\|Results"; then
        echo "  ✅ Tavily API连接正常"
    else
        echo "  ⚠️  Tavily API测试失败，请检查密钥"
        ALL_OK=false
    fi
else
    echo "  ⚠️  TAVILY_API_KEY未设置，跳过API测试"
    ALL_OK=false
fi

echo ""

# 检查cron任务
echo "检查定时任务..."
CRON_COUNT=$(openclaw cron list 2>/dev/null | grep -c "cron" || echo "0")
if [ "$CRON_COUNT" -ge "10" ]; then
    echo "  ✅ 定时任务已创建 ($CRON_COUNT 个)"
else
    echo "  ⚠️  定时任务数量不足 ($CRON_COUNT 个)"
    ALL_OK=false
fi

echo ""

# 最终报告
echo "===================="
if [ "$ALL_OK" = true ]; then
    echo -e "\033[32m✅ 迁移验证通过！\033[0m"
else
    echo -e "\033[33m⚠️  迁移完成，但部分验证未通过，请检查上述问题\033[0m"
fi
echo "===================="
echo ""
echo "📊 迁移摘要:"
echo "  • 工作区位置: $WORKSPACE_DIR"
echo "  • 定时任务数: $CRON_COUNT 个"
echo "  • 环境变量: $([ -n "$TAVILY_API_KEY" ] && echo "已配置" || echo "未配置")"
echo ""
echo "🚀 下一步操作:"
echo "  1. 发送测试消息确认飞书连接:"
echo "     openclaw message send --channel feishu --message '迁移测试'"
echo ""
echo "  2. 按照 MIGRATION_CHECKLIST.md 完成所有验证"
echo ""
echo "  3. 等待明天09:00第一个自动任务"
echo ""
echo "💡 常用命令:"
echo "  openclaw status      - 查看系统状态"
echo "  openclaw cron list   - 查看定时任务"
echo "  openclaw doctor      - 系统诊断"
echo ""
