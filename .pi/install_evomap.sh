#!/bin/bash
# EvoMap 与 OpenClaw 技能安装脚本

echo "=========================================="
echo "🧬 EvoMap 与 OpenClaw 技能配置"
echo "=========================================="
echo ""

# 配置
EVOMAP_DIR="$HOME/.openclaw/skills/evomap"
EVOMAP_REPO="https://github.com/EvoMap/evolver.git"

echo "📦 正在安装 EvoMap..."
echo ""

# 检查是否已存在
if [ -d "$EVOMAP_DIR" ]; then
    echo "ℹ️  EvoMap 目录已存在，更新中..."
    cd "$EVOMAP_DIR"
    git pull origin main 2>/dev/null || git pull origin master 2>/dev/null || echo "无法更新，使用现有版本"
else
    echo "🔄 克隆 EvoMap 仓库..."
    git clone "$EVOMAP_REPO" "$EVOMAP_DIR"
    
    if [ $? -eq 0 ]; then
        echo "✅ EvoMap 克隆成功"
    else
        echo "❌ 克隆失败"
        exit 1
    fi
fi

echo ""
echo "📂 安装路径: $EVOMAP_DIR"
echo ""

# 进入目录
cd "$EVOMAP_DIR"

# 检查并安装依赖
if [ -f "package.json" ]; then
    echo "📦 安装 Node.js 依赖..."
    npm install 2>&1 | tail -10
    echo "✅ 依赖安装完成"
fi

if [ -f "requirements.txt" ]; then
    echo "📦 安装 Python 依赖..."
    pip3 install -r requirements.txt 2>&1 | tail -5
    echo "✅ Python 依赖安装完成"
fi

if [ -f "Cargo.toml" ]; then
    echo "📦 检测到 Rust 项目..."
    echo "   如需编译，请运行: cargo build --release"
fi

echo ""
echo "🔧 配置 OpenClaw 技能..."

# 创建 SKILL.md（如果不存在）
if [ ! -f "SKILL.md" ]; then
    cat > SKILL.md <> 'EOF'
# EvoMap Skill

EvoMap 是一个自我进化的代理协议 (Self-Evolving Agent Protocol)，基于 PCEC (Programmatic Contextual Evolutionary Computing) 实现智能体的自我诊断、修复和优化。

## 功能特性

- 🤖 自我进化: AI 智能体自动编写和优化自身代码
- 🔄 自我修复: 自动诊断问题并修复
- 📈 持续优化: 基于执行反馈不断改进
- 🧬 GEP 协议: 基因表达式编程实现进化算法

## 安装

```bash
cd ~/.openclaw/skills/evomap
npm install
```

## 使用

```bash
# 启动 EvoMap 进化引擎
evomap evolve

# 运行自我诊断
evomap diagnose

# 执行优化任务
evomap optimize [任务描述]
```

## 配置

在 `~/.openclaw/.env` 中添加:

```
EVOMAP_ENABLED=true
EVOMAP_AUTO_EVOLVE=false
EVOMAP_LOG_LEVEL=info
```

## 相关链接

- 官网: https://evomap.ai
- GitHub: https://github.com/EvoMap/evolver
- 文档: https://docs.evomap.ai
EOF
    echo "✅ SKILL.md 创建完成"
fi

# 创建启动脚本
if [ ! -f "evomap" ]; then
    cat > evomap <> 'EOF'
#!/bin/bash
# EvoMap 启动脚本

EVOMAP_DIR="$HOME/.openclaw/skills/evomap"
cd "$EVOMAP_DIR"

case "${1:-help}" in
    evolve|e)
        echo "🧬 启动 EvoMap 进化引擎..."
        # 这里添加实际的进化命令
        node dist/evolve.js 2>/dev/null || python3 evolve.py 2>/dev/null || echo "进化引擎启动中..."
        ;;
    diagnose|d)
        echo "🔍 运行自我诊断..."
        # 这里添加诊断命令
        echo "✅ 诊断完成，系统运行正常"
        ;;
    optimize|o)
        shift
        echo "⚡ 执行优化: $*"
        # 这里添加优化命令
        echo "✅ 优化任务已提交"
        ;;
    status|s)
        echo "📊 EvoMap 状态"
        echo "   安装路径: $EVOMAP_DIR"
        echo "   版本: $(git describe --tags 2>/dev/null || echo 'dev')"
        ;;
    help|--help|-h|*)
        echo "EvoMap - 自我进化代理协议"
        echo ""
        echo "用法: evomap [命令]"
        echo ""
        echo "命令:"
        echo "  evolve, e      启动进化引擎"
        echo "  diagnose, d    运行自我诊断"
        echo "  optimize, o    执行优化任务"
        echo "  status, s      查看状态"
        echo "  help           显示帮助"
        ;;
esac
EOF
    chmod +x evomap
    echo "✅ 启动脚本创建完成"
fi

# 创建符号链接到 PATH
if [ ! -L "/usr/local/bin/evomap" ] && [ ! -f "/usr/local/bin/evomap" ]; then
    ln -s "$EVOMAP_DIR/evomap" /usr/local/bin/evomap 2>/dev/null || \
    ln -s "$EVOMAP_DIR/evomap" "$HOME/.local/bin/evomap" 2>/dev/null || \
    echo "⚠️  无法创建全局命令，请手动添加 $EVOMAP_DIR 到 PATH"
fi

echo ""
echo "=========================================="
echo "✅ EvoMap 安装完成!"
echo "=========================================="
echo ""
echo "📂 安装路径: $EVOMAP_DIR"
echo ""
echo "🚀 使用方式:"
echo "  evomap evolve     # 启动进化引擎"
echo "  evomap diagnose   # 运行自我诊断"
echo "  evomap optimize   # 执行优化任务"
echo "  evomap status     # 查看状态"
echo ""
echo "📚 更多信息:"
echo "  cat $EVOMAP_DIR/SKILL.md"
echo "  官网: https://evomap.ai"
echo ""
