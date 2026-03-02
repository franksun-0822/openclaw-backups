#!/bin/bash
# Cubox全部文章自动化整理 - 快捷命令
# 使用方法: cubox-auto

echo "🐾 Cubox全部文章自动化整理"
echo "=========================="
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python3"
    exit 1
fi

# 执行分类脚本
python3 ~/.openclaw/workspace/tools/cubox_all_articles_auto_classifier.py

echo ""
echo "✅ 完成！分类结果保存在 ~/Obsidian/Cubox-V4/"
