#!/bin/bash
# openclaw-maintenance.sh - OpenClaw 定期维护脚本
# 防止配置警告和状态问题

set -e

echo "🦞 OpenClaw 维护脚本"
echo "====================="
echo ""

# 1. 修复目录权限
echo "🔧 检查目录权限..."
if [ -d "$HOME/.openclaw" ]; then
    chmod 700 "$HOME/.openclaw"
    echo "   ✅ ~/.openclaw 权限已设置为 700"
fi

# 2. 检查重复插件
echo "🔧 检查重复插件..."
if [ -d "$HOME/.openclaw/extensions/feishu" ] && [ -d "$HOME/.npm-global/lib/node_modules/openclaw/extensions/feishu" ]; then
    echo "   ⚠️ 发现重复飞书插件"
    read -p "   是否删除本地重复插件? [y/N] " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf "$HOME/.openclaw/extensions/feishu"
        echo "   ✅ 本地重复插件已移除"
    fi
else
    echo "   ✅ 无重复插件"
fi

# 3. 清理孤儿转录文件
echo "🔧 清理孤儿转录文件..."
SESSIONS_DIR="$HOME/.openclaw/agents/main/sessions"
if [ -f "$SESSIONS_DIR/sessions.json" ]; then
    # 获取有效的session ID
    VALID_SESSIONS=$(grep -o '"sessionId": "[^"]*"' "$SESSIONS_DIR/sessions.json" | cut -d'"' -f4)
    
    ORPHAN_COUNT=0
    for file in "$SESSIONS_DIR"/*.jsonl; do
        if [ -f "$file" ]; then
            BASENAME=$(basename "$file" .jsonl)
            if ! echo "$VALID_SESSIONS" | grep -q "$BASENAME"; then
                # 检查是否有对应的.lock文件
                if [ ! -f "$file.lock" ]; then
                    echo "   发现孤儿文件: $BASENAME.jsonl"
                    ORPHAN_COUNT=$((ORPHAN_COUNT + 1))
                fi
            fi
        fi
    done
    
    if [ $ORPHAN_COUNT -gt 0 ]; then
        echo "   发现 $ORPHAN_COUNT 个孤儿转录文件"
        read -p "   是否清理? [y/N] " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            for file in "$SESSIONS_DIR"/*.jsonl; do
                if [ -f "$file" ]; then
                    BASENAME=$(basename "$file" .jsonl)
                    if ! echo "$VALID_SESSIONS" | grep -q "$BASENAME"; then
                        if [ ! -f "$file.lock" ]; then
                            rm "$file"
                            echo "   已删除: $BASENAME.jsonl"
                        fi
                    fi
                fi
            done
            echo "   ✅ 孤儿文件已清理"
        fi
    else
        echo "   ✅ 无孤儿文件"
    fi
fi

# 4. 检查会话锁文件
echo "🔧 检查会话锁文件..."
LOCK_FILES=$(find "$SESSIONS_DIR" -name "*.lock" 2>/dev/null | wc -l)
if [ $LOCK_FILES -gt 0 ]; then
    echo "   发现 $LOCK_FILES 个锁文件"
    for lock in "$SESSIONS_DIR"/*.lock; do
        if [ -f "$lock" ]; then
            # 检查进程是否存活
            LOCK_PID=$(cat "$lock" 2>/dev/null | grep -o '"pid":[0-9]*' | cut -d':' -f2)
            if [ -n "$LOCK_PID" ]; then
                if ! kill -0 "$LOCK_PID" 2>/dev/null; then
                    BASENAME=$(basename "$lock" .lock)
                    echo "   发现 stale 锁文件: $BASENAME (pid $LOCK_PID 不存在)"
                    rm "$lock"
                    echo "   ✅ 已删除 stale 锁文件"
                fi
            fi
        fi
    done
else
    echo "   ✅ 无锁文件"
fi

# 5. 检查配置完整性
echo "🔧 检查配置完整性..."
CONFIG_FILE="$HOME/.openclaw/openclaw.json"
if [ -f "$CONFIG_FILE" ]; then
    # 检查 plugins.allow 是否设置
    if ! grep -q '"plugins"' "$CONFIG_FILE" || ! grep -q '"allow"' "$CONFIG_FILE"; then
        echo "   ⚠️ plugins.allow 未设置，可能导致插件重复加载"
        echo "   建议: 在配置中添加 plugins.allow 明确允许的插件列表"
    fi
fi

echo ""
echo "✅ 维护完成"
echo ""
echo "建议将此脚本添加到定时任务:"
echo "  openclaw cron add --name maintenance --cron '0 0 * * 0' --command '$HOME/.openclaw/workspace/tools/openclaw-maintenance.sh'"
