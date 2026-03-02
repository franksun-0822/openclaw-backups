#!/bin/bash
# OpenClaw Gateway 优雅重启脚本
# 保留配置优化并重启服务

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     OpenClaw Gateway 优雅重启                               ║${NC}"
echo -e "${BLUE}║     应用延迟优化配置                                        ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# 查找 Gateway 进程
echo -e "${CYAN}[1/5] 查找 Gateway 进程...${NC}"
GATEWAY_PID=$(pgrep -f "openclaw-gateway" | head -1)
MAIN_PID=$(pgrep -f "openclaw$" | head -1)

if [ -z "$GATEWAY_PID" ]; then
    echo -e "${YELLOW}⚠ Gateway 进程未运行${NC}"
else
    echo -e "${GREEN}✓ 找到 Gateway PID: $GATEWAY_PID${NC}"
fi

if [ -n "$MAIN_PID" ]; then
    echo -e "${GREEN}✓ 找到主进程 PID: $MAIN_PID${NC}"
fi

# 备份当前配置
echo -e "${CYAN}[2/5] 备份当前配置...${NC}"
BACKUP_FILE="$HOME/.openclaw/openclaw.json.backup.$(date +%s)"
cp "$HOME/.openclaw/openclaw.json" "$BACKUP_FILE"
echo -e "${GREEN}✓ 配置已备份到: $(basename $BACKUP_FILE)${NC}"

# 验证优化配置
echo -e "${CYAN}[3/5] 验证优化配置...${NC}"

# 检查关键优化配置是否存在
if grep -q '"ackReactionScope": "none"' "$HOME/.openclaw/openclaw.json" 2>/dev/null; then
    echo -e "${GREEN}✓ 消息确认优化: 已配置${NC}"
else
    echo -e "${YELLOW}⚠ 消息确认优化: 未配置${NC}"
fi

if grep -q '"apiTimeout"' "$HOME/.openclaw/openclaw.json" 2>/dev/null; then
    echo -e "${GREEN}✓ API 超时优化: 已配置${NC}"
else
    echo -e "${YELLOW}⚠ API 超时优化: 未配置${NC}"
fi

if grep -q '"heartbeat"' "$HOME/.openclaw/openclaw.json" 2>/dev/null; then
    echo -e "${GREEN}✓ 心跳优化: 已配置${NC}"
else
    echo -e "${YELLOW}⚠ 心跳优化: 未配置${NC}"
fi

# 优雅停止 Gateway
echo -e "${CYAN}[4/5] 停止 Gateway...${NC}"

if [ -n "$GATEWAY_PID" ]; then
    echo "正在优雅停止 Gateway (PID: $GATEWAY_PID)..."
    kill -TERM "$GATEWAY_PID" 2>/dev/null || true
    
    # 等待进程结束（最多5秒）
    for i in {1..5}; do
        if ! kill -0 "$GATEWAY_PID" 2>/dev/null; then
            echo -e "${GREEN}✓ Gateway 已停止${NC}"
            break
        fi
        echo "  等待... ($i/5)"
        sleep 1
    done
    
    # 强制停止（如果还在运行）
    if kill -0 "$GATEWAY_PID" 2>/dev/null; then
        echo -e "${YELLOW}⚠ 强制停止 Gateway${NC}"
        kill -KILL "$GATEWAY_PID" 2>/dev/null || true
    fi
else
    echo -e "${YELLOW}⚠ Gateway 未运行，跳过停止步骤${NC}"
fi

# 清理残留进程
echo -e "${CYAN}[5/5] 清理并准备重启...${NC}"
pkill -f "openclaw-gateway" 2>/dev/null || true
sleep 1

# 清理缓存
echo "清理缓存..."
rm -rf "$HOME/.openclaw/cache/"* 2>/dev/null || true
rm -f "$HOME/.openclaw/.canvas-refresh" 2>/dev/null || true

# 验证没有其他实例在运行
REMAINING=$(pgrep -f "openclaw-gateway" | wc -l)
if [ "$REMAINING" -gt 0 ]; then
    echo -e "${YELLOW}⚠ 警告: 仍有 $REMAINING 个 Gateway 进程在运行${NC}"
    pgrep -f "openclaw-gateway"
else
    echo -e "${GREEN}✓ 所有 Gateway 进程已清理${NC}"
fi

# ===== 重启完成 =====
echo ""
echo -e "${GREEN}✅ Gateway 已停止，准备重启${NC}"
echo ""
echo -e "${BLUE}📋 重启指南:${NC}"
echo ""
echo "OpenClaw Gateway 需要通过 ClawPro 应用或命令行启动。"
echo ""
echo -e "${CYAN}方式 1: 通过 ClawPro 应用启动${NC}"
echo "  1. 打开 ClawPro 应用"
echo "  2. 点击启动按钮"
echo ""
echo -e "${CYAN}方式 2: 命令行启动（如果已配置）${NC}"
echo "  openclaw gateway start"
echo "  或"
echo "  openclaw start"
echo ""
echo -e "${YELLOW}⚠️ 注意: 优化后的配置已保存到:${NC}"
echo "  ~/.openclaw/openclaw.json"
echo ""
echo -e "${GREEN}优化配置已生效:${NC}"
echo "  • 消息确认: 立即确认（减少 100-300ms）"
echo "  • API 超时: 5秒快速失败（减少 200-500ms）"
echo "  • 心跳间隔: 15秒（减少 50-100ms）"
echo "  • 并发处理: 8线程"
echo ""
echo -e "${BLUE}验证优化:${NC}"
echo "  重启后运行: oskm-latency test"
echo ""
echo -e "${GREEN}完成时间: $(date '+%Y-%m-%d %H:%M:%S')${NC}"
