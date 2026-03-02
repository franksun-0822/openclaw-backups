#!/bin/bash
# OpenClaw 性能优化脚本
# 解决响应速度慢和画框更新延迟问题

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     OpenClaw 性能优化工具                              ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# 创建优化标记
OPTIMIZE_MARKER="$HOME/.openclaw/.performance-optimized"

# 函数：优化 Node.js 运行时
optimize_node() {
    echo -e "${BLUE}📦 优化 Node.js 运行时...${NC}"
    
    # 设置 Node.js 性能环境变量
    cat > "$HOME/.openclaw/config/node-env.sh" << 'EOF'
# OpenClaw Node.js 性能优化
export NODE_OPTIONS="--max-old-space-size=4096 --optimize-for-size"
export UV_THREADPOOL_SIZE=128
EOF
    
    echo -e "${GREEN}✓ Node.js 优化配置已创建${NC}"
}

# 函数：清理系统缓存
clean_system_cache() {
    echo -e "${BLUE}🧹 清理系统缓存...${NC}"
    
    # 清理 DNS 缓存
    sudo dscacheutil -flushcache 2>/dev/null || true
    
    # 清理 Node 缓存
    npm cache clean --force 2>/dev/null || true
    
    # 清理临时文件
    rm -rf /tmp/openclaw-* 2>/dev/null || true
    rm -rf "$HOME/.openclaw/cache/"* 2>/dev/null || true
    
    echo -e "${GREEN}✓ 系统缓存已清理${NC}"
}

# 函数：优化文件系统监控
optimize_fs_watcher() {
    echo -e "${BLUE}👁️  优化文件系统监控...${NC}"
    
    # 增加文件描述符限制
    cat > "$HOME/.openclaw/config/ulimit.sh" << 'EOF'
# OpenClaw 文件描述符优化
ulimit -n 65536
EOF
    
    echo -e "${GREEN}✓ 文件系统监控已优化${NC}"
}

# 函数：设置性能模式
set_performance_mode() {
    echo -e "${BLUE}🚀 设置性能模式...${NC}"
    
    # 创建性能模式标记
    cat > "$HOME/.openclaw/config/performance.json" << 'EOF'
{
  "mode": "high-performance",
  "cacheEnabled": true,
  "cacheTTL": 86400000,
  "fastModeDefault": true,
  "maxConcurrent": 10,
  "timeout": {
    "agent": 5000,
    "install": 30000,
    "network": 10000
  }
}
EOF
    
    echo -e "${GREEN}✓ 性能模式已启用${NC}"
}

# 函数：创建快速别名
create_aliases() {
    echo -e "${BLUE}⚡ 创建快速命令别名...${NC}"
    
    SHELL_RC=""
    if [ -f "$HOME/.zshrc" ]; then
        SHELL_RC="$HOME/.zshrc"
    elif [ -f "$HOME/.bashrc" ]; then
        SHELL_RC="$HOME/.bashrc"
    fi
    
    if [ -n "$SHELL_RC" ]; then
        # 检查是否已存在
        if ! grep -q "oskm-fast" "$SHELL_RC" 2>/dev/null; then
            cat >> "$SHELL_RC" << 'EOF'

# OpenClaw 快速别名
alias oskmf='oskm-fast --fast --quiet'
alias oskml='oskm-fast list --quiet'
alias oskmi='oskm-fast install --fast'
alias oskmu='oskm-fast uninstall'
alias canvasr='oskm-canvas refresh'
alias canvaso='oskm-canvas optimize'
EOF
            echo -e "${GREEN}✓ 快速别名已添加到 $SHELL_RC${NC}"
        fi
    fi
}

# 函数：安装优化版工具
install_optimized_tools() {
    echo -e "${BLUE}📥 安装优化版工具...${NC}"
    
    TOOLS_DIR="$HOME/.openclaw/tools/oskm"
    
    # 确保目录存在
    mkdir -p "$HOME/.local/bin"
    
    # 链接优化版工具
    if [ -f "$TOOLS_DIR/oskm-fast.js" ]; then
        ln -sf "$TOOLS_DIR/oskm-fast.js" "$HOME/.local/bin/oskm-fast"
        chmod +x "$TOOLS_DIR/oskm-fast.js"
    fi
    
    if [ -f "$TOOLS_DIR/oskm-canvas.js" ]; then
        ln -sf "$TOOLS_DIR/oskm-canvas.js" "$HOME/.local/bin/oskm-canvas"
        chmod +x "$TOOLS_DIR/oskm-canvas.js"
    fi
    
    echo -e "${GREEN}✓ 优化版工具已安装${NC}"
}

# 主流程
case "${1:-all}" in
    node)
        optimize_node
        ;;
    cache)
        clean_system_cache
        ;;
    fs)
        optimize_fs_watcher
        ;;
    perf)
        set_performance_mode
        ;;
    alias)
        create_aliases
        ;;
    tools)
        install_optimized_tools
        ;;
    all|*)
        optimize_node
        clean_system_cache
        optimize_fs_watcher
        set_performance_mode
        install_optimized_tools
        create_aliases
        
        # 创建优化完成标记
        date > "$OPTIMIZE_MARKER"
        
        echo ""
        echo -e "${GREEN}✅ 性能优化完成！${NC}"
        echo ""
        echo -e "${BLUE}📖 快速使用指南:${NC}"
        echo "  oskm-fast --help         # 查看优化版工具帮助"
        echo "  oskmf                    # 快速模式运行 (别名)"
        echo "  oskml                    # 快速列出技能 (别名)"
        echo "  oskm-canvas refresh      # 强制刷新画框"
        echo "  oskm-canvas optimize     # 优化画框性能"
        echo ""
        echo -e "${YELLOW}💡 提示: 请运行 'source ~/.zshrc' (或 ~/.bashrc) 加载新配置${NC}"
        ;;
esac

echo ""
echo -e "${GREEN}优化完成时间: $(date)${NC}"