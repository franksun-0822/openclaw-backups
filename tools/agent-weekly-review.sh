#!/bin/bash
# agent-weekly-review.sh - Agent 周度学习回顾 (简化版)
# 每周自动汇总所有Agent的学习成果

set -e

# 参数
AGENT="$1"  # 如果指定，只回顾该Agent；否则回顾所有
WEEK="${2:-$(date +%Y-W%U)}"  # 默认当前周

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 路径配置
WORKSPACE="/Users/sunhongliang/.openclaw/workspace"
MEMORY_DIR="$WORKSPACE/memory"
LEARNING_DIR="$MEMORY_DIR/learning"
REPORT_DIR="$MEMORY_DIR/weekly-reports"

mkdir -p "$REPORT_DIR"

DATE_STR=$(date +"%Y-%m-%d")
YEAR=$(echo $WEEK | cut -d'-' -f1)
WEEK_NUM=$(echo $WEEK | cut -d'W' -f2)

echo "📊 Agent 周度学习回顾"
echo "======================"
echo "周期: $WEEK (第${WEEK_NUM}周)"
echo "日期: $DATE_STR"
echo ""

# 如果指定了特定Agent
if [ -n "$AGENT" ]; then
    AGENTS="$AGENT"
    echo "🎯 回顾对象: $AGENT"
else
    AGENTS="master coder writer tester reviewer copywriter media-editor media-operator"
    echo "🎯 回顾对象: 所有Agent (共8个)"
fi
echo ""

# 创建周报文件
REPORT_FILE="$REPORT_DIR/weekly-report-${WEEK}.md"

cat > "$REPORT_FILE" << EOF
# Agent 团队周度学习报告

**报告周期**: $WEEK (第${WEEK_NUM}周)  
**生成时间**: $DATE_STR  
**回顾对象**: 所有Agent

---

## 📈 总体概况

| Agent | 本周任务 | 成功率 | 主要收获 |
|-------|---------|--------|----------|
EOF

# 收集每个Agent的数据
for agent in $AGENTS; do
    echo -e "${BLUE}[$agent]${NC} 分析中..."
    
    # 查找本周的学习记录数量
    LEARN_COUNT=$(find "$LEARNING_DIR/$YEAR" -name "${agent}_*_learn.md" 2>/dev/null | wc -l)
    
    # 读取统计数据
    STATS_FILE="$LEARNING_DIR/${agent}_stats.json"
    TOTAL=0
    SUCCESS=0
    RATE="N/A"
    
    if [ -f "$STATS_FILE" ]; then
        TOTAL=$(python3 -c "import json; d=json.load(open('$STATS_FILE')); print(d.get('total_tasks',0))" 2>/dev/null || echo 0)
        SUCCESS=$(python3 -c "import json; d=json.load(open('$STATS_FILE')); print(d.get('success_count',0))" 2>/dev/null || echo 0)
        
        if [ $TOTAL -gt 0 ]; then
            RATE=$(python3 -c "print(f'{$SUCCESS * 100 // $TOTAL}%')" 2>/dev/null || echo "0%")
        fi
    fi
    
    echo "| @$agent | $TOTAL | $RATE | 待总结 |" >> "$REPORT_FILE"
done

echo "" >> "$REPORT_FILE"
echo "---" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

# 各Agent详细回顾
echo "## 📝 各Agent详细回顾" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

for agent in $AGENTS; do
    echo -e "${YELLOW}[$agent]${NC} 生成详细报告..."
    
    # 读取统计数据
    STATS_FILE="$LEARNING_DIR/${agent}_stats.json"
    TOTAL=0
    SUCCESS=0
    
    if [ -f "$STATS_FILE" ]; then
        TOTAL=$(python3 -c "import json; d=json.load(open('$STATS_FILE')); print(d.get('total_tasks',0))" 2>/dev/null || echo 0)
        SUCCESS=$(python3 -c "import json; d=json.load(open('$STATS_FILE')); print(d.get('success_count',0))" 2>/dev/null || echo 0)
    fi
    
    FAILURE=$((TOTAL - SUCCESS))
    
    cat >> "$REPORT_FILE" << EOF
### @$agent

**本周任务**: $TOTAL 个  
**成功**: $SUCCESS | **失败**: $FAILURE

#### ✅ 成功经验
EOF

    # 提取该Agent本周的学习记录
    LEARN_FILES=$(find "$LEARNING_DIR/$YEAR" -name "${agent}_*_learn.md" 2>/dev/null | head -3)
    if [ -n "$LEARN_FILES" ]; then
        FOUND_SUCCESS=false
        for file in $LEARN_FILES; do
            if [ -f "$file" ]; then
                # 提取成功经验部分
                SUCCESSES=$(sed -n '/### ✅ 成功经验/,/### ❌→✅ 改进机会/p' "$file" 2>/dev/null | grep "^-" | head -3)
                if [ -n "$SUCCESSES" ]; then
                    echo "$SUCCESSES" | sed 's/^-/- /' >> "$REPORT_FILE"
                    FOUND_SUCCESS=true
                fi
            fi
        done
        if [ "$FOUND_SUCCESS" = false ]; then
            echo "- (本周暂无学习记录)" >> "$REPORT_FILE"
        fi
    else
        echo "- (本周暂无学习记录)" >> "$REPORT_FILE"
    fi

    cat >> "$REPORT_FILE" << EOF

#### ❌→✅ 改进机会
EOF

    # 提取改进机会
    if [ -n "$LEARN_FILES" ]; then
        FOUND_IMPROVEMENT=false
        for file in $LEARN_FILES; do
            if [ -f "$file" ]; then
                IMPROVEMENTS=$(sed -n '/### ❌→✅ 改进机会/,/### 💡 新发现/p' "$file" 2>/dev/null | grep "^\*\*问题\*\*" | head -2)
                if [ -n "$IMPROVEMENTS" ]; then
                    echo "$IMPROVEMENTS" | sed 's/\*\*问题\*\*:/-/' >> "$REPORT_FILE"
                    FOUND_IMPROVEMENT=true
                fi
            fi
        done
        if [ "$FOUND_IMPROVEMENT" = false ]; then
            echo "- (本周暂无改进记录)" >> "$REPORT_FILE"
        fi
    else
        echo "- (本周暂无改进记录)" >> "$REPORT_FILE"
    fi

    cat >> "$REPORT_FILE" << EOF

#### 📊 技能进化
| 技能 | 当前等级 | 进化方向 |
|------|---------|----------|
EOF

    # 技能进化 (从stats.json读取)
    if [ -f "$STATS_FILE" ]; then
        SKILLS=$(python3 << PYCODE
import json
import sys
try:
    with open('$STATS_FILE') as f:
        d = json.load(f)
    skills = d.get('skills', {})
    for skill, data in skills.items():
        level = data.get('level', '-')
        change = data.get('change', '-')
        print(f'| {skill} | {level} | {change} |')
    if not skills:
        print('| - | - | - |')
except:
    print('| - | - | - |')
PYCODE
)
        echo "$SKILLS" >> "$REPORT_FILE"
    else
        echo "| - | - | - |" >> "$REPORT_FILE"
    fi

    echo "" >> "$REPORT_FILE"
done

# 团队整体分析
cat >> "$REPORT_FILE" << EOF
---

## 🎯 团队整体分析

### 本周亮点
- **最佳表现**: [待填写]
- **最大进步**: [待填写]
- **最佳协作**: [待填写]

### 共性问题
- [问题1]: [涉及Agent] → [改进建议]
- [问题2]: [涉及Agent] → [改进建议]

### 知识沉淀
- **新增最佳实践**: [待填写]
- **更新的SOP**: [待填写]
- **工具库扩充**: [待填写]

### 下周重点
- [重点1]: 涉及 [Agent列表]
- [重点2]: 涉及 [Agent列表]

---

## 🚀 进化建议

### 短期优化 (下周)
- [具体行动1]
- [具体行动2]

### 中期规划 (本月)
- [规划1]
- [规划2]

---

*本报告由 agent-weekly-review.sh 自动生成*  
*生成时间: $DATE_STR*
EOF

echo ""
echo -e "${GREEN}✅ 周度回顾报告已生成${NC}"
echo "📄 报告文件: $REPORT_FILE"
echo ""
echo "报告包含:"
echo "  - 总体概况"
echo "  - 各Agent详细回顾"
echo "  - 团队整体分析"
echo "  - 进化建议"
echo ""
echo "请查阅报告并填写待完善部分。"
