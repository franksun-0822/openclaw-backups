#!/bin/bash
# master-scheduler.sh - Master Agent 调度脚本
# 使用 Superpowers Skills 协调子Agent工作

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 配置
WORKSPACE="/Users/sunhongliang/.openclaw/workspace"
AGENTS_DIR="$WORKSPACE/agents"
LOGS_DIR="$WORKSPACE/logs/agent-runs"
mkdir -p "$LOGS_DIR"

# 任务ID生成
TASK_ID=$(date +%Y%m%d_%H%M%S)
LOG_FILE="$LOGS_DIR/master_$TASK_ID.log"

log_info "🎯 Master Agent 启动"
log_info "任务ID: $TASK_ID"
log_info "日志: $LOG_FILE"
echo ""

# 获取任务描述
TASK="$1"
if [ -z "$TASK" ]; then
    log_error "请提供任务描述"
    echo "用法: ./master-scheduler.sh '任务描述'"
    exit 1
fi

log_info "任务: $TASK"
echo ""

# ============================================
# Phase 1: writing-plans (任务分解)
# ============================================
log_info "📋 Phase 1: 任务分解 (writing-plans)"

# 这里模拟 Master Agent 的思考过程
cat > "$LOG_FILE" << EOF
# Master Agent 任务日志
## 任务ID: $TASK_ID
## 时间: $(date)
## 原始任务: $TASK

## Phase 1: 任务分解
EOF

# 根据任务关键词决定子任务
if echo "$TASK" | grep -qi "开发\|代码\|实现\|编写"; then
    SUBTASKS=("design:架构设计" "code:核心实现" "test:测试验证" "doc:文档编写")
    log_success "识别为开发任务，分解为4个子任务"
elif echo "$TASK" | grep -qi "文档\|说明\|指南"; then
    SUBTASKS=("outline:大纲规划" "write:文档编写" "review:内容审查")
    log_success "识别为文档任务，分解为3个子任务"
elif echo "$TASK" | grep -qi "测试\|验证\|bug\|修复"; then
    SUBTASKS=("analyze:问题分析" "fix:修复实现" "test:回归测试")
    log_success "识别为测试任务，分解为3个子任务"
elif echo "$TASK" | grep -qi "文案\|营销\|品牌\|推广"; then
    SUBTASKS=("strategy:策略规划" "copy:文案创作" "review:内容审查")
    log_success "识别为文案任务，分解为3个子任务"
elif echo "$TASK" | grep -qi "剪辑\|视频\|制作\|后期"; then
    SUBTASKS=("script:脚本规划" "edit:剪辑制作" "optimize:优化导出")
    log_success "识别为剪辑任务，分解为3个子任务"
elif echo "$TASK" | grep -qi "运营\|增长\|涨粉\|数据"; then
    SUBTASKS=("analysis:数据分析" "strategy:运营策略" "execution:执行优化")
    log_success "识别为运营任务，分解为3个子任务"
else
    SUBTASKS=("analyze:需求分析" "plan:方案规划" "execute:具体执行")
    log_success "识别为通用任务，分解为3个子任务"
fi

echo ""
log_info "子任务列表:"
for subtask in "${SUBTASKS[@]}"; do
    echo "  - ${subtask%%:*}: ${subtask#*:}"
done
echo ""

# ============================================
# Phase 2: subagent-driven-development
# ============================================
log_info "🚀 Phase 2: 子Agent执行 (subagent-driven-development)"
echo ""

# 显示推荐的子Agent调用方式
log_info "推荐的子Agent调用:"
echo ""

if echo "$TASK" | grep -qi "开发\|代码\|实现\|编写"; then
    echo "  1. @coder - 架构设计"
    echo "     sessions_spawn --agent coder --task '设计 $TASK 的架构' --mode session"
    echo ""
    echo "  2. @coder - 核心实现"
    echo "     sessions_spawn --agent coder --task '实现 $TASK 的核心代码' --mode session"
    echo ""
    echo "  3. @tester - 测试验证"
    echo "     sessions_spawn --agent tester --task '为 $TASK 编写测试用例' --mode session"
    echo ""
    echo "  4. @writer - 文档编写"
    echo "     sessions_spawn --agent writer --task '编写 $TASK 的使用文档' --mode session"
    echo ""
elif echo "$TASK" | grep -qi "文档\|说明"; then
    echo "  1. @writer - 大纲规划"
    echo "     sessions_spawn --agent writer --task '规划 $TASK 的文档结构' --mode session"
    echo ""
    echo "  2. @writer - 文档编写"
    echo "     sessions_spawn --agent writer --task '编写 $TASK 文档' --mode session"
    echo ""
    echo "  3. @reviewer - 内容审查"
    echo "     sessions_spawn --agent reviewer --task '审查 $TASK 文档质量' --mode session"
    echo ""
elif echo "$TASK" | grep -qi "文案\|营销\|品牌"; then
    echo "  1. @copywriter - 策略规划"
    echo "     sessions_spawn --agent copywriter --task '制定 $TASK 的文案策略' --mode session"
    echo ""
    echo "  2. @copywriter - 文案创作"
    echo "     sessions_spawn --agent copywriter --task '创作 $TASK 文案' --mode session"
    echo ""
    echo "  3. @reviewer - 内容审查"
    echo "     sessions_spawn --agent reviewer --task '审查 $TASK 文案质量' --mode session"
    echo ""
elif echo "$TASK" | grep -qi "剪辑\|视频\|制作"; then
    echo "  1. @media-editor - 脚本规划"
    echo "     sessions_spawn --agent media-editor --task '规划 $TASK 的剪辑脚本' --mode session"
    echo ""
    echo "  2. @media-editor - 剪辑制作"
    echo "     sessions_spawn --agent media-editor --task '制作 $TASK 视频' --mode session"
    echo ""
    echo "  3. @media-operator - 发布策略"
    echo "     sessions_spawn --agent media-operator --task '制定 $TASK 发布策略' --mode session"
    echo ""
elif echo "$TASK" | grep -qi "运营\|增长\|涨粉"; then
    echo "  1. @media-operator - 数据分析"
    echo "     sessions_spawn --agent media-operator --task '分析 $TASK 运营数据' --mode session"
    echo ""
    echo "  2. @media-operator - 策略制定"
    echo "     sessions_spawn --agent media-operator --task '制定 $TASK 增长策略' --mode session"
    echo ""
    echo "  3. @copywriter - 内容支持"
    echo "     sessions_spawn --agent copywriter --task '创作 $TASK 所需文案' --mode session"
    echo ""
fi

echo ""

# ============================================
# Phase 3: requesting-code-review (可选)
# ============================================
log_info "👀 Phase 3: 代码审查 (requesting-code-review) [可选]"
echo ""
echo "  如需代码审查，调用:"
echo "    sessions_spawn --agent reviewer --task '审查 [文件路径] 的代码' --mode session"
echo ""

# ============================================
# Phase 4: verification-before-completion
# ============================================
log_info "✅ Phase 4: 完成验证 (verification-before-completion)"
echo ""
echo "  验证清单:"
echo "    - [ ] 所有子任务已完成"
echo "    - [ ] 代码/文档质量达标"
echo "    - [ ] 测试通过"
echo "    - [ ] 无Critical问题"
echo ""

# ============================================
# 输出汇总
# ============================================
log_success "🎉 任务调度完成!"
echo ""
echo "========================================"
echo "任务ID: $TASK_ID"
echo "日志: $LOG_FILE"
echo "========================================"
echo ""
echo "下一步操作:"
echo "1. 根据推荐调用子Agent"
echo "2. 收集子Agent结果"
echo "3. 执行verification-before-completion"
echo "4. 输出最终交付物"
echo ""
