#!/bin/bash
# AI学习成长 - 每周任务生成器
# 每周一 09:00 自动执行，生成本周具体学习任务

WEEK_NUM=$(date +%U)
YEAR=$(date +%Y)
CURRENT_DATE=$(date +%Y-%m-%d)

echo "📚 AI学习成长 - 第${WEEK_NUM}周任务生成"
echo "生成时间: ${CURRENT_DATE}"
echo ""

# 根据当前周数确定学习阶段
case $WEEK_NUM in
    09|10)  # 3月第一周、第二周
        PHASE="Phase 1 - Week 1-2"
        THEME="对话AI mastery"
        TASKS=(
            "Day 1-2: ChatGPT基础使用（注册、界面、基础对话）"
            "Day 3-4: 提示词工程基础（角色设定、任务拆解）"
            "Day 5-6: Claude深度使用（长文本分析、代码辅助）"
            "Day 7: Kimi中文优化（文档处理、中文提示词）"
        )
        GOALS=(
            "掌握ChatGPT/Claude/Kimi基础使用"
            "建立10+基础提示词模板"
            "用AI优化3个工作流程"
        )
        ;;
    11|12)  # 3月第三周、第四周
        PHASE="Phase 1 - Week 3-4"
        THEME="办公提效工具"
        TASKS=(
            "Day 1-2: Notion AI知识管理"
            "Day 3-4: 飞书妙记+智能文档"
            "Day 5-6: Gamma/Beautiful.ai PPT生成"
            "Day 7: 周复盘+模板整理"
        )
        GOALS=(
            "建立个人AI知识库"
            "掌握会议自动化记录"
            "30分钟完成PPT制作"
        )
        ;;
    13|14)  # 4月第一周、第二周
        PHASE="Phase 1 - Week 5-6"
        THEME="编程辅助工具"
        TASKS=(
            "Day 1-2: Cursor IDE安装配置"
            "Day 3-4: AI辅助编程实战"
            "Day 5-6: GitHub Copilot使用"
            "Day 7: 完成第一个Python脚本"
        )
        GOALS=(
            "能用自然语言写简单代码"
            "完成3个数据分析脚本"
            "掌握AI编程工作流"
        )
        ;;
    15|16)  # 4月第三周、第四周
        PHASE="Phase 1 - Week 7-8"
        THEME="创意生成工具"
        TASKS=(
            "Day 1-2: Midjourney图像生成"
            "Day 3-4: 可灵AI视频制作"
            "Day 5-6: 讯飞智文文案写作"
            "Day 7: 作品整理+输出"
        )
        GOALS=(
            "制作10张专业配图"
            "完成3个短视频"
            "建立文案模板库"
        )
        ;;
    *)
        PHASE="自定义学习阶段"
        THEME="根据进度调整"
        TASKS=("请查看ai-learning-path/README.md")
        GOALS=("请与教练确认本周目标")
        ;;
esac

echo "🎯 本周学习主题: ${THEME}"
echo "📖 所属阶段: ${PHASE}"
echo ""

echo "📋 本周每日任务:"
for i in "${!TASKS[@]}"; do
    echo "  $((i+1)). ${TASKS[$i]}"
done
echo ""

echo "🎯 本周目标:"
for goal in "${GOALS[@]}"; do
    echo "  ✅ ${goal}"
done
echo ""

echo "⏰ 每日提醒时间:"
echo "  09:00 - 学习启动提醒"
echo "  12:00 - 午间进度检查"
echo "  18:00 - 下班学习提醒"
echo "  21:00 - 晚间复盘打卡"
echo ""

echo "📊 打卡要求:"
echo "  1. 每日AI工具使用>2小时"
echo "  2. 记录1个新提示词技巧"
echo "  3. 完成当日学习任务"
echo "  4. 21:00前提交学习打卡"
echo ""
