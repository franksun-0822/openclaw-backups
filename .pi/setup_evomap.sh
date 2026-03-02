#!/bin/bash
# EvoMap 一键配置脚本

echo "=========================================="
echo "🧬 EvoMap 配置向导"
echo "=========================================="
echo ""

EVOMAP_DIR="$HOME/.openclaw/skills/evomap"
cd "$EVOMAP_DIR" || exit 1

# 1. 安装依赖
echo "📦 检查依赖..."
if [ -f "package.json" ]; then
    echo "   安装 npm 依赖..."
    npm install 2>&1 | tail -5
fi

# 2. 创建启动脚本
echo ""
echo "🔧 创建启动脚本..."

mkdir -p "$HOME/.openclaw/workspace/.pi"

cat > "$HOME/.openclaw/workspace/.pi/evomap" <> 'EOF'
#!/bin/bash
# EvoMap 启动器

cd "$HOME/.openclaw/skills/evomap" || exit 1

case "${1:-help}" in
    start)
        echo "🧬 启动 EvoMap 进化引擎..."
        node index.js
        ;;
    loop)
        echo "🔄 启动持续进化模式..."
        node index.js --loop
        ;;
    review)
        echo "👀 启动审查模式..."
        node index.js --review
        ;;
    status)
        if pgrep -f "evolver" > /dev/null; then
            echo "✅ EvoMap 正在运行"
        else
            echo "❌ EvoMap 未运行"
        fi
        ;;
    strategy)
        shift
        strat="${1:-balanced}"
        echo "⚙️  使用策略: $strat"
        EVOLVE_STRATEGY="$strat" node index.js --loop
        ;;
    help|--help|-h)
        echo "EvoMap - 能力进化引擎"
        echo ""
        echo "用法: evomap [命令]"
        echo ""
        echo "命令:"
        echo "  start       启动单次进化"
        echo "  loop        启动持续进化"
        echo "  review      审查模式"
        echo "  status      查看状态"
        echo "  strategy    指定策略运行"
        echo "              (balanced/innovate/harden/repair-only)"
        echo "  help        显示帮助"
        echo ""
        echo "示例:"
        echo "  evomap start"
        echo "  evomap loop"
        echo "  evomap strategy innovate"
        ;;
    *)
        echo "未知命令: $1"
        echo "运行 'evomap help' 查看帮助"
        exit 1
        ;;
esac
EOF

chmod +x "$HOME/.openclaw/workspace/.pi/evomap"
echo "   ✅ 启动脚本已创建"

# 3. 配置环境变量
echo ""
echo "⚙️  配置环境变量..."

if ! grep -q "EVOLVE_STRATEGY" "$HOME/.zshrc" 2>/dev/null; then
    echo "" >> "$HOME/.zshrc"
    echo "# EvoMap 配置" >> "$HOME/.zshrc"
    echo 'export EVOLVE_STRATEGY=balanced' >> "$HOME/.zshrc"
    echo "   ✅ 已添加到 ~/.zshrc"
else
    echo "   ✅ 环境变量已配置"
fi

# 4. 创建 GEP 资产目录
echo ""
echo "📁 创建 GEP 资产目录..."
mkdir -p assets/gep
touch assets/gep/genes.json
touch assets/gep/capsules.json
touch assets/gep/events.jsonl

# 初始化 genes.json
if [ ! -s assets/gep/genes.json ]; then
    echo '[]' > assets/gep/genes.json
fi

# 初始化 capsules.json
if [ ! -s assets/gep/capsules.json ]; then
    echo '[]' > assets/gep/capsules.json
fi

echo "   ✅ GEP 目录已创建"

# 5. 创建快捷命令
echo ""
echo "🔗 创建快捷命令..."

# 添加到 PATH
if ! grep -q ".openclaw/workspace/.pi" "$HOME/.zshrc" 2>/dev/null; then
    echo 'export PATH="$HOME/.openclaw/workspace/.pi:$PATH"' >> "$HOME/.zshrc"
    echo "   ✅ PATH 已更新"
fi

echo ""
echo "=========================================="
echo "✅ EvoMap 配置完成!"
echo "=========================================="
echo ""
echo "🚀 使用方式:"
echo ""
echo "  1. 重新加载配置:"
echo "     source ~/.zshrc"
echo ""
echo "  2. 启动 EvoMap:"
echo "     evomap start        # 单次进化"
echo "     evomap loop         # 持续进化"
echo "     evomap review       # 审查模式"
echo ""
echo "  3. 指定策略:"
echo "     evomap strategy innovate    # 创新模式"
echo "     evomap strategy harden      # 稳定模式"
echo "     evomap strategy repair-only # 修复模式"
echo ""
echo "📂 安装路径: $EVOMAP_DIR"
echo "⚙️  配置文件: ~/.zshrc"
echo "🧬 GEP 资产: $EVOMAP_DIR/assets/gep/"
echo ""
echo "📚 更多信息:"
echo "  cat $EVOMAP_DIR/README.zh-CN.md"
echo ""
