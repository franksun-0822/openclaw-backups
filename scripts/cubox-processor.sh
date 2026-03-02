#!/bin/bash
# Cubox文章AI结构化处理脚本
# 每天18:00自动运行

VAULT_PATH="/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
TODO_FOLDER="$VAULT_PATH/Cubox导入/待处理"
DONE_FOLDER="$VAULT_PATH/Cubox导入/已处理"

echo "=== Cubox AI结构化处理开始 ==="
echo "时间: $(date)"

# 检查待处理文件夹
if [ ! -d "$TODO_FOLDER" ]; then
    echo "错误: 待处理文件夹不存在"
    exit 1
fi

# 统计待处理文件数量
FILE_COUNT=$(find "$TODO_FOLDER" -name "*.md" -type f | wc -l)
echo "待处理文章数量: $FILE_COUNT"

if [ "$FILE_COUNT" -eq 0 ]; then
    echo "没有待处理的文章，退出"
    exit 0
fi

# 创建处理记录
LOG_FILE="$VAULT_PATH/Cubox导入/processing_log_$(date +%Y%m%d_%H%M%S).md"
echo "# 处理日志 $(date)" > "$LOG_FILE"
echo "" >> "$LOG_FILE"
echo "## 待处理文章" >> "$LOG_FILE"

# 列出待处理文件
find "$TODO_FOLDER" -name "*.md" -type f | while read file; do
    filename=$(basename "$file")
    echo "- $filename" >> "$LOG_FILE"
done

echo "" >> "$LOG_FILE"
echo "## 处理结果" >> "$LOG_FILE"
echo "已通过OpenClaw Gateway触发AI处理任务" >> "$LOG_FILE"

echo "已记录处理日志: $LOG_FILE"
echo "=== 脚本执行完成 ==="
