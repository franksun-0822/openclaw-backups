#!/bin/bash
# OpenClaw 终极性能优化 - 一键解决响应慢和画框延迟
# 运行: ./ultimate-optimize.sh

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

print_header() {
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║     OpenClaw 终极性能优化                                  ║${NC}"
    echo -e "${BLUE}║     解决: 响应速度慢 | 画框更新延迟                        ║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

print_header

# ===== 步骤 1: 安装优化工具 =====
echo -e "${CYAN}[1/6] 安装高性能工具...${NC}"

TOOLS_DIR="$HOME/.openclaw/tools/oskm"
mkdir -p "$HOME/.local/bin"

# 安装优化版工具
ln -sf "$TOOLS_DIR/oskm-fast.js" "$HOME/.local/bin/oskm-fast" 2>/dev/null || true
ln -sf "$TOOLS_DIR/oskm-canvas.js" "$HOME/.local/bin/oskm-canvas" 2>/dev/null || true
ln -sf "$TOOLS_DIR/oskm-benchmark.js" "$HOME/.local/bin/oskm-benchmark" 2>/dev/null || true

chmod +x "$TOOLS_DIR"/*.js

echo -e "${GREEN}✓ 工具已安装${NC}"

# ===== 步骤 2: 清理缓存 =====
echo -e "${CYAN}[2/6] 深度清理缓存...${NC}"

# 清理 oskm 缓存
rm -rf "$HOME/.openclaw/cache/"* 2>/dev/null || true
rm -rf "$HOME/.openclaw/.canvas-*" 2>/dev/null || true

# 清理系统缓存
rm -rf /tmp/openclaw-* 2>/dev/null || true

# 清理 Node 缓存
npm cache clean --force 2>/dev/null || true

echo -e "${GREEN}✓ 缓存已清理${NC}"

# ===== 步骤 3: 优化画框 =====
echo -e "${CYAN}[3/6] 优化画框系统...${NC}"

# 创建画框刷新信号
mkdir -p "$HOME/.openclaw"
echo "$(date +%s)000" > "$HOME/.openclaw/.canvas-refresh"

# 创建性能配置文件
cat > "$HOME/.openclaw/config/canvas-optimized.json" << 'EOF'
{
  "refreshMode": "immediate",
  "cacheEnabled": false,
  "autoRefresh": true,
  "updateDelay": 0
}
EOF

echo -e "${GREEN}✓ 画框已优化${NC}"

# ===== 步骤 4: 配置快速别名 =====
echo -e "${CYAN}[4/6] 配置快速命令...${NC}"

SHELL_RC=""
if [ -f "$HOME/.zshrc" ]; then
    SHELL_RC="$HOME/.zshrc"
elif [ -f "$HOME/.bashrc" ]; then
    SHELL_RC="$HOME/.bashrc"
fi

if [ -n "$SHELL_RC" ]; then
    # 删除旧的 oskm 别名（避免冲突）
    sed -i.bak '/# OpenClaw 快速别名/d' "$SHELL_RC" 2>/dev/null || true
    sed -i.bak '/alias oskm/d' "$SHELL_RC" 2>/dev/null || true
    
    # 添加新的优化别名
    cat >> "$SHELL_RC" << 'EOF'

# OpenClaw 快速别名
alias oskmf='oskm-fast --fast --quiet'
alias oskml='oskm-fast list --quiet'
alias oskmi='oskm-fast install --fast'
alias oskmu='oskm-fast uninstall'
alias oskmc='oskm-canvas'
alias oskmb='oskm-benchmark'
EOF
    
    echo -e "${GREEN}✓ 快速别名已添加到 $(basename $SHELL_RC)${NC}"
fi

# ===== 步骤 5: 创建快捷脚本 =====
echo -e "${CYAN}[5/6] 创建快捷脚本...${NC}"

# 创建快速刷新脚本
cat > "$HOME/.local/bin/claw-refresh" << 'EOF'
#!/bin/bash
# 快速刷新 OpenClaw 画框
node "$HOME/.openclaw/tools/oskm/oskm-canvas.js" refresh "$@"
EOF
chmod +x "$HOME/.local/bin/claw-refresh"

# 创建优化脚本
cat > "$HOME/.local/bin/claw-optimize" << 'EOF'
#!/bin/bash
# 一键优化 OpenClaw 性能
"$HOME/.openclaw/workspace/tools/oskm/ultimate-optimize.sh"
EOF
chmod +x "$HOME/.local/bin/claw-optimize"

echo -e "${GREEN}✓ 快捷脚本已创建${NC}"

# ===== 步骤 6: 验证优化 =====
echo -e "${CYAN}[6/6] 验证优化效果...${NC}"

# 测试优化版速度
START=$(date +%s%N)
oskm-fast list --quiet --fast >/dev/null 2>&1 || node "$TOOLS_DIR/oskm-fast.js" list --quiet --fast >/dev/null 2>&1
END=$(date +%s%N)
DURATION=$(( (END - START) / 1000000 ))

if [ $DURATION -lt 100 ]; then
    echo -e "${GREEN}✓ 响应速度优秀 (${DURATION}ms)${NC}"
elif [ $DURATION -lt 300 ]; then
    echo -e "${YELLOW}⚠ 响应速度良好 (${DURATION}ms)${NC}"
else
    echo -e "${YELLOW}⚠ 响应速度一般 (${DURATION}ms)，建议重启终端${NC}"
fi

# 创建优化标记
date > "$HOME/.openclaw/.ultimate-optimized"

# ===== 完成 =====
echo ""
echo -e "${GREEN}✅ 终极优化完成！${NC}"
echo ""
echo -e "${BLUE}📖 优化后使用指南:${NC}"
echo ""
echo -e "${CYAN}快速命令 (无需等待 Agent 检测):${NC}"
echo "  oskmf              # 快速执行（跳过检测）"
echo "  oskml              # 快速列出技能"
echo "  oskmi <skill>      # 快速安装技能"
echo ""
echo -e "${CYAN}画框管理:${NC}"
echo "  claw-refresh       # 强制刷新画框"
echo "  oskmc refresh      # 同上"
echo "  oskmc optimize     # 深度优化画框"
echo ""
echo -e "${CYAN}性能测试:${NC}"
echo "  oskmb test         # 测试响应速度"
echo "  oskmb both         # 优化后测试"
echo ""
echo -e "${CYAN}完整优化:${NC}"
echo "  claw-optimize      # 重新运行此优化脚本"
echo ""
echo -e "${YELLOW}💡 提示: 请运行 'source ~/.zshrc' (或 ~/.bashrc) 加载新配置${NC}"
echo ""
echo -e "${GREEN}优化完成时间: $(date '+%Y-%m-%d %H:%M:%S')${NC}"
