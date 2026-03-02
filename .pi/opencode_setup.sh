# OpenCode 配置与使用指南

echo "=========================================="
echo "🎯 OpenCode 安装与配置完成"
echo "=========================================="
echo ""

# 检查安装
echo "✅ 已安装组件:"
npm list -g --depth=0 2>&1 | grep -i opencode | sed 's/^/   /'
echo ""

# 创建配置目录
CONFIG_DIR="$HOME/.config/opencode"
mkdir -p "$CONFIG_DIR"

echo "📁 配置目录: $CONFIG_DIR"
echo ""

echo "=========================================="
echo "📖 OpenCode 使用指南"
echo "=========================================="
echo ""
echo "OpenCode 是一个开源的 AI 编程助手，类似于 Claude Code。"
echo ""
echo "🔧 核心组件:"
echo "  1. opencode-studio-server (v2.2.2)"
echo "     - OpenCode Studio 后端服务器"
echo "     - 管理 OpenCode 配置和会话"
echo ""
echo "  2. @opencode-ai/sdk (v1.2.10)"
echo "     - OpenCode 官方 SDK"
echo "     - 提供 TypeScript API 接口"
echo ""
echo "🚀 快速开始:"
echo ""
echo "1. 配置 API Key"
echo "   OpenCode 需要 AI 模型的 API Key 才能工作。"
echo ""
echo "   方式一: 环境变量"
echo "     export OPENAI_API_KEY='sk-your-openai-key'"
echo "     export ANTHROPIC_API_KEY='sk-ant-your-anthropic-key'"
echo "     export GOOGLE_API_KEY='your-google-api-key'"
echo ""
echo "   方式二: 配置文件"
echo "   创建 ~/.config/opencode/config.json:"
echo '   {'
echo '     "providers": {'
echo '       "openai": {'
echo '         "apiKey": "your-openai-key"'
echo '       },'
echo '       "anthropic": {'
echo '         "apiKey": "your-anthropic-key"'
echo '       }'
echo '     }'
echo '   }'
echo ""
echo "2. 启动 OpenCode Studio Server"
echo "   opencode-studio-server"
echo "   # 服务器将在默认端口运行"
echo "   # 通常访问: http://localhost:3000"
echo ""
echo "📝 常用命令:"
echo "  opencode-studio-server       # 启动服务器"
echo "  opencode-studio-server --help # 查看帮助"
echo "  opencode-studio-server --port 8080 # 指定端口"
echo ""
echo "⚠️  注意事项:"
echo "  1. API Key 安全: 不要将 API Key 提交到 Git"
echo "  2. 费用控制: 注意 API 调用费用，设置限额"
echo "  3. 模型选择: 根据任务选择合适的模型"
echo ""
echo "=========================================="
echo ""
echo "✅ OpenCode 安装完成！"
echo ""
echo "🚀 下一步:"
echo "  1. 配置你的 AI API Key"
echo "  2. 运行: opencode-studio-server"
echo "  3. 访问 http://localhost:3000"
echo ""
