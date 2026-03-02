#!/bin/bash
# OpenClaw Skill Manager 安装脚本

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     OpenClaw Skill Manager (oskm) 安装程序             ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# 检测操作系统
OS=$(uname -s)
ARCH=$(uname -m)

echo -e "${BLUE}📋 系统信息:${NC}"
echo "  操作系统: $OS"
echo "  架构: $ARCH"
echo ""

# 检查 Node.js
if ! command -v node &> /dev/null; then
    echo -e "${YELLOW}⚠️  未检测到 Node.js，请先安装 Node.js 16+${NC}"
    echo "  安装指南: https://nodejs.org/"
    exit 1
fi

NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
echo -e "${BLUE}✓ Node.js 版本: $(node --version)${NC}"

if [ "$NODE_VERSION" -lt 16 ]; then
    echo -e "${YELLOW}⚠️  Node.js 版本过低，需要 16+${NC}"
    exit 1
fi

# 确定安装路径
INSTALL_DIR="$HOME/.openclaw/tools/oskm"
BIN_DIR="$HOME/.local/bin"

# 创建目录
echo -e "${BLUE}📁 创建安装目录...${NC}"
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"

# 复制文件
echo -e "${BLUE}📦 安装 oskm...${NC}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp "$SCRIPT_DIR/oskm.js" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/package.json" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/README.md" "$INSTALL_DIR/"

# 创建启动脚本
cat > "$INSTALL_DIR/oskm" << 'EOF'
#!/usr/bin/env bash
node "$HOME/.openclaw/tools/oskm/oskm.js" "$@"
EOF

chmod +x "$INSTALL_DIR/oskm"

# 创建软链接
ln -sf "$INSTALL_DIR/oskm" "$BIN_DIR/oskm"

# 确保 BIN_DIR 在 PATH 中
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    SHELL_RC=""
    if [ -f "$HOME/.zshrc" ]; then
        SHELL_RC="$HOME/.zshrc"
    elif [ -f "$HOME/.bashrc" ]; then
        SHELL_RC="$HOME/.bashrc"
    fi
    
    if [ -n "$SHELL_RC" ]; then
        echo -e "${BLUE}📝 添加 PATH 到 $SHELL_RC${NC}"
        echo "export PATH=\"$BIN_DIR:\$PATH\"" >> "$SHELL_RC"
    fi
fi

# 初始化
echo -e "${BLUE}🚀 初始化 oskm...${NC}"
"$INSTALL_DIR/oskm" init

echo ""
echo -e "${GREEN}✅ oskm 安装成功!${NC}"
echo ""
echo -e "${BLUE}📖 快速开始:${NC}"
echo "  oskm agents      # 检测已安装的 Agent"
echo "  oskm link-all    # 链接所有 Agent"
echo "  oskm list        # 查看已安装技能"
echo "  oskm help        # 查看帮助"
echo ""
echo -e "${YELLOW}💡 提示: 请重新加载 shell 配置或运行 'source ~/.zshrc' (或 ~/.bashrc)${NC}"
echo ""
echo -e "${GREEN}开始使用: oskm --help${NC}"