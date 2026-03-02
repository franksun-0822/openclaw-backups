#!/bin/bash
# 招财个人助理启动脚本

cd "$(dirname "$0")"

# 检查参数
if [ $# -eq 0 ]; then
    echo "🐾 招财个人助理"
    echo ""
    echo "用法:"
    echo "  ./run.sh '搜 OpenClaw'          - 知识查询"
    echo "  ./run.sh '记 明天开会'           - 快速笔记"
    echo "  ./run.sh '提醒 吃药 5分钟后'     - 定时提醒"
    echo "  ./run.sh '总结'                  - 日报总结"
    echo "  ./run.sh '帮助'                  - 显示帮助"
    echo ""
    echo "交互模式:"
    echo "  ./run.sh --interactive"
    exit 0
fi

# 交互模式
if [ "$1" == "--interactive" ] || [ "$1" == "-i" ]; then
    echo "🐾 招财个人助理已启动"
    echo "输入 '退出' 结束会话"
    echo ""
    while true; do
        echo -n "> "
        read -r message
        if [ "$message" == "退出" ] || [ "$message" == "exit" ] || [ "$message" == "quit" ]; then
            echo "再见！👋"
            break
        fi
        if [ -n "$message" ]; then
            python3 personal_assistant.py "$message"
            echo ""
        fi
    done
else
    # 直接执行命令
    python3 personal_assistant.py "$@"
fi
