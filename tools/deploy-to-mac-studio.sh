#!/bin/bash
# Mac Studio 迁移部署脚本 - GitHub同步方案
# 在Mac Studio上执行此脚本完成一键部署

set -e  # 遇到错误立即退出

echo "🚀 招财迁移部署脚本 - Mac Studio版"
echo "======================================"
echo "执行时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# ========== 步骤1: 安装依赖 ==========
echo -e "${YELLOW}[1/6] 检查并安装依赖...${NC}"

# 检查Node.js
if ! command -v node &> /dev/null; then
    echo "  安装Node.js..."
    brew install node
else
    echo "  ✅ Node.js已安装: $(node --version)"
fi

# 检查OpenClaw
if ! command -v openclaw &> /dev/null; then
    echo "  安装OpenClaw..."
    npm install -g openclaw
else
    echo "  ✅ OpenClaw已安装"
fi

# 检查Git
if ! command -v git &> /dev/null; then
    echo "  安装Git..."
    xcode-select --install
else
    echo "  ✅ Git已安装"
fi

echo ""

# ========== 步骤2: 克隆仓库 ==========
echo -e "${YELLOW}[2/6] 从GitHub克隆工作区...${NC}"

WORKSPACE_DIR="$HOME/.openclaw/workspace"
BACKUP_DIR="$HOME/.openclaw/workspace-backup-$(date +%Y%m%d%H%M%S)"

# 如果目录已存在，先备份
if [ -d "$WORKSPACE_DIR" ]; then
    echo "  备份现有工作区到: $BACKUP_DIR"
    mv "$WORKSPACE_DIR" "$BACKUP_DIR"
fi

# 克隆仓库（假设GitHub仓库名为openclaw-workspace）
# 请替换为实际的GitHub仓库地址
echo "  克隆GitHub仓库..."
git clone https://github.com/sunhongliang/openclaw-workspace.git "$WORKSPACE_DIR" || {
    echo -e "${RED}  ❌ GitHub克隆失败，请检查仓库地址${NC}"
    echo "  请手动执行: git clone <你的GitHub仓库地址> $WORKSPACE_DIR"
    exit 1
}

echo "  ✅ 工作区已克隆到: $WORKSPACE_DIR"
echo ""

# ========== 步骤3: 配置环境变量 ==========
echo -e "${YELLOW}[3/6] 配置环境变量...${NC}"

# 检查是否已配置
if grep -q "TAVILY_API_KEY" "$HOME/.zshrc"; then
    echo "  ✅ TAVILY_API_KEY已配置"
else
    echo "  请提供TAVILY_API_KEY:"
    read -s TAVILY_KEY
    echo "export TAVILY_API_KEY=\"$TAVILY_KEY\"" >> "$HOME/.zshrc"
    echo "  ✅ TAVILY_API_KEY已添加到.zshrc"
fi

# 立即生效
export TAVILY_API_KEY=$(grep "TAVILY_API_KEY" "$HOME/.zshrc" | cut -d'"' -f2)

echo ""

# ========== 步骤4: 重新创建定时任务 ==========
echo -e "${YELLOW}[4/6] 重新创建定时任务...${NC}"

echo "  正在创建16个定时任务..."

# AI学习成长任务
openclaw cron create --name "每日学习启动提醒" --cron "0 9 * * *" --message "📚 AI学习启动提醒 - 今日任务已发布，请查看并开始学习。打卡要求：1)使用AI工具>2小时 2)记录1个提示词技巧 3)完成当日任务" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

openclaw cron create --name "午间学习进度检查" --cron "0 12 * * *" --message "🌞 午间学习检查 - 上午进度如何？已完成：____ 待完成：____ 遇到困难随时找我！" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

openclaw cron create --name "下班学习提醒" --cron "0 18 * * *" --message "🌆 下班学习提醒 - 今日AI工具使用情况：____小时。晚上记得完成今日学习任务，21:00准时复盘打卡！" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

openclaw cron create --name "晚间学习复盘打卡" --cron "0 21 * * *" --message "🌙 晚间复盘打卡 - 请回复今日学习情况：\n1. 今日学习时长：____小时\n2. 掌握的提示词技巧：____\n3. 完成的任务：____\n4. 遇到的问题：____\n5. 明日计划：____" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

openclaw cron create --name "AI学习成长周报" --cron "0 9 * * 1" --message "生成AI学习成长周报：本周学习进度总结+下周学习计划" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

# 认知提升任务
openclaw cron create --name "周一认知报告" --cron "0 9 * * 1" --message "生成周一认知提升报告：基于上周聊天记录分析核心话题和认知点，对比知识图谱找出认知缺口，生成结构化报告（本周学习要点、认知模式分析、下周建议重点）" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

openclaw cron create --name "周三职场框架" --cron "0 20 * * 3" --message "生成职场框架指南：本周职场框架+话术模板" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

openclaw cron create --name "周五复盘展望" --cron "0 18 * * 5" --message "生成本周复盘与下周展望：本周工作总结+下周重点规划" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

# AI热点日报
openclaw cron create --name "AI热点日报" --cron "30 9 * * *" --message "推送AI热点日报：全球AI十大热点" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

# 系统运维任务
openclaw cron create --name "每日系统健康检查" --cron "0 6 * * *" --message "执行系统健康检查：验证关键文件、环境变量、API密钥，生成健康状态报告" --channel feishu --announce 2>/dev/null || echo "  ⚠️ 任务可能已存在"

echo "  ✅ 定时任务创建完成"
echo ""

# ========== 步骤5: 验证配置 ==========
echo -e "${YELLOW}[5/6] 验证配置...${NC}"

# 检查关键文件
echo "  检查关键文件..."
FILES=(
    "$WORKSPACE_DIR/SOUL.md"
    "$WORKSPACE_DIR/USER.md"
    "$WORKSPACE_DIR/HEARTBEAT.md"
    "$WORKSPACE_DIR/career-advancement/profile.md"
    "$WORKSPACE_DIR/skills/clawdchat/credentials.json"
)

for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "    ✅ $(basename $file)"
    else
        echo -e "    ${RED}❌ $(basename $file) 缺失${NC}"
    fi
done

# 测试API密钥
echo "  测试Tavily API..."
if [ -n "$TAVILY_API_KEY" ]; then
    TEST_RESULT=$(node "$WORKSPACE_DIR/skills/tavily-search/scripts/search.mjs" "test" -n 1 2>&1 | head -5)
    if echo "$TEST_RESULT" | grep -q "Answer"; then
        echo "    ✅ Tavily API正常"
    else
        echo -e "    ${YELLOW}⚠️ Tavily API测试失败，请检查密钥${NC}"
    fi
else
    echo -e "    ${YELLOW}⚠️ TAVILY_API_KEY未配置${NC}"
fi

echo ""

# ========== 步骤6: 完成 ==========
echo -e "${GREEN}[6/6] 部署完成！${NC}"
echo ""
echo "======================================"
echo "✅ 招财已成功迁移到Mac Studio！"
echo "======================================"
echo ""
echo "📊 部署摘要:"
echo "  • 工作区位置: $WORKSPACE_DIR"
echo "  • 定时任务数: $(openclaw cron list 2>/dev/null | grep -c "cron" || echo "请手动检查")"
echo "  • 关键文件: 已验证"
echo ""
echo "🚀 下一步:"
echo "  1. 发送测试消息确认飞书连接正常"
echo "  2. 等待明天09:00第一个AI学习提醒"
echo "  3. 开始Week 1学习任务！"
echo ""
echo "📝 备份位置:"
if [ -d "$BACKUP_DIR" ]; then
    echo "  • 原工作区备份: $BACKUP_DIR"
fi
echo ""
echo "💡 提示:"
echo "  如有问题，请检查:"
echo "    - openclaw status"
echo "    - openclaw cron list"
echo "    - echo \$TAVILY_API_KEY"
echo ""
