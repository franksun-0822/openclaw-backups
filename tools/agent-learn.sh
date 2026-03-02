#!/bin/bash
# agent-learn.sh - Agent 自动学习钩子
# 在每次任务完成后执行

set -e

# 参数解析
AGENT="$1"
TASK_ID="$2"
TASK_TYPE="$3"
RESULT="$4"  # success/failure

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 路径配置
WORKSPACE="/Users/sunhongliang/.openclaw/workspace"
MEMORY_DIR="$WORKSPACE/memory"
LEARNING_DIR="$MEMORY_DIR/learning/$(date +%Y/%m)"
LOGS_DIR="$WORKSPACE/logs/agent-runs"

mkdir -p "$LEARNING_DIR"

# 获取任务信息
TASK_LOG="$LOGS_DIR/${AGENT}_${TASK_ID}.log"
DATE_STR=$(date +"%Y-%m-%d %H:%M:%S")

echo "🧠 Agent 学习钩子启动"
echo "======================"
echo "Agent: $AGENT"
echo "Task: $TASK_ID"
echo "Time: $DATE_STR"
echo ""

# 创建学习记录
LEARN_FILE="$LEARNING_DIR/${AGENT}_${TASK_ID}_learn.md"

cat > "$LEARN_FILE" << EOF
# 学习记录: $AGENT - $TASK_ID

## 元信息
- **Agent**: $AGENT
- **任务ID**: $TASK_ID
- **任务类型**: $TASK_TYPE
- **执行时间**: $DATE_STR
- **执行结果**: $RESULT

## 任务回顾

### 任务描述
[待填写: 任务的目标和要求]

### 执行过程
[待填写: 关键步骤和决策点]

## 学习萃取

### ✅ 成功经验 (Keep)
- [经验1]
- [经验2]

### ❌→✅ 改进机会 (Improve)
- **问题**: [描述]
  - **根因**: [分析]
  - **改进**: [方案]

### 💡 新发现 (Discovery)
- [新工具/新方法/新认知]

### 🛠️ 工具积累
- [新增工具或技巧]

## 知识沉淀

- [ ] 更新 SOUL.md
- [ ] 更新知识图谱
- [ ] 分享经验给其他Agent

## 行动项

1. [具体行动1]
2. [具体行动2]

---
*自动生成的学习模板 - 请补充具体内容*
EOF

echo "✅ 学习记录已创建: $LEARN_FILE"
echo ""

# 更新Agent的学习统计
STATS_FILE="$MEMORY_DIR/learning/${AGENT}_stats.json"
if [ -f "$STATS_FILE" ]; then
    # 更新现有统计
    python3 << PYEOF
import json
import sys

try:
    with open('$STATS_FILE', 'r') as f:
        stats = json.load(f)
    
    stats['total_tasks'] = stats.get('total_tasks', 0) + 1
    if '$RESULT' == 'success':
        stats['success_count'] = stats.get('success_count', 0) + 1
    else:
        stats['failure_count'] = stats.get('failure_count', 0) + 1
    
    # 记录最近任务
    if 'recent_tasks' not in stats:
        stats['recent_tasks'] = []
    stats['recent_tasks'].insert(0, {
        'task_id': '$TASK_ID',
        'type': '$TASK_TYPE',
        'result': '$RESULT',
        'date': '$DATE_STR'
    })
    # 只保留最近10个
    stats['recent_tasks'] = stats['recent_tasks'][:10]
    
    with open('$STATS_FILE', 'w') as f:
        json.dump(stats, f, indent=2)
    
    print(f"📊 已更新 {stats['total_tasks']} 个任务统计")
except Exception as e:
    print(f"⚠️ 更新统计失败: {e}")
PYEOF
else
    # 创建新统计
    cat > "$STATS_FILE" << EOF
{
  "agent": "$AGENT",
  "total_tasks": 1,
  "success_count": $(if [ "$RESULT" == "success" ]; then echo 1; else echo 0; fi),
  "failure_count": $(if [ "$RESULT" == "failure" ]; then echo 1; else echo 0; fi),
  "recent_tasks": [
    {
      "task_id": "$TASK_ID",
      "type": "$TASK_TYPE",
      "result": "$RESULT",
      "date": "$DATE_STR"
    }
  ],
  "skills": {},
  "created_at": "$DATE_STR"
}
EOF
    echo "📊 已创建学习统计"
fi

echo ""
echo "🎯 下一步建议:"
echo "1. 补充学习记录的具体内容"
echo "2. 更新 SOUL.md 中的最佳实践"
echo "3. 识别可复用的模式和工具"
echo ""
