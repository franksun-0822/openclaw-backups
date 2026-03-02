#!/bin/bash
# OpenCode 安装脚本
# 尝试多种方式安装 OpenCode

echo "=========================================="
echo "🔧 OpenCode 安装向导"
echo "=========================================="
echo ""

# 检查 Node.js
if ! command -v node >/dev/null 2>&1; then
    echo "❌ Node.js 未安装"
    echo "请先安装 Node.js: https://nodejs.org/"
    exit 1
fi

echo "✅ Node.js 版本: $(node --version)"
echo "✅ npm 版本: $(npm --version)"
echo ""

# 尝试安装 OpenCode 相关包
echo "📦 正在安装 OpenCode 组件..."
echo ""

# 1. 安装 opencode-studio-server
echo "1️⃣  安装 opencode-studio-server..."
npm install -g opencode-studio-server 2>&1 | tail -5

# 2. 安装 @opencode-ai/sdk
echo ""
echo "2️⃣  安装 @opencode-ai/sdk..."
npm install -g @opencode-ai/sdk 2>&1 | tail -5

# 3. 尝试安装 oh-my-opencode (插件框架)
echo ""
echo "3️⃣  安装 oh-my-opencode (插件框架)..."
npm install -g oh-my-opencode 2>&1 | tail -5 || echo "   (可选组件)"

echo ""
echo "=========================================="
echo "✅ OpenCode 组件安装完成"
echo "=========================================="
echo ""

# 检查安装结果
echo "📋 已安装的组件:"
echo ""

if command -v opencode-studio-server >/dev/null 2>&1; then
    echo "✅ opencode-studio-server"
    echo "   路径: $(which opencode-studio-server)"
fi

if command -v opencode >/dev/null 2>&1; then
    echo "✅ opencode CLI"
    echo "   路径: $(which opencode)"
    echo "   版本: $(opencode --version 2>&1)"
fi

if npm list -g @opencode-ai/sdk 2>&1 | grep -q "@opencode-ai/sdk"; then
    echo "✅ @opencode-ai/sdk"
fi

if npm list -g oh-my-opencode 2>&1 | grep -q "oh-my-opencode"; then
    echo "✅ oh-my-opencode"
fi

echo ""
echo "=========================================="
echo "📖 使用说明"
echo "=========================================="
echo ""
echo "OpenCode 是一个开源的 AI 编程助手，类似于 Claude Code。"
echo ""
echo "基本用法:"
echo "  opencode-studio-server  # 启动 OpenCode Studio 服务器"
echo ""
echo "如需配置 API Key:"
echo "  export OPENAI_API_KEY='your-api-key'"
echo "  # 或配置其他模型提供商的 key"
echo ""
echo "配置文件位置:"
echo "  ~/.config/opencode/"
echo ""
