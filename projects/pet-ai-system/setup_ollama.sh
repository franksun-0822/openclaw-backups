#!/bin/bash
# setup_ollama.sh - Ollama + 本地大模型一键安装脚本

set -e

echo "🚀 开始安装 Ollama 本地部署环境..."
echo "=========================================="

# 检测操作系统
OS=$(uname -s)
ARCH=$(uname -m)

echo "📱 检测系统: $OS $ARCH"

# 安装Ollama
install_ollama() {
    echo "📦 安装 Ollama..."
    
    if [[ "$OS" == "Darwin" ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew install ollama
        else
            curl -fsSL https://ollama.com/install.sh | sh
        fi
    elif [[ "$OS" == "Linux" ]]; then
        # Linux
        curl -fsSL https://ollama.com/install.sh | sh
    else
        echo "❌ 不支持的操作系统: $OS"
        exit 1
    fi
    
    echo "✅ Ollama 安装完成"
}

# 拉取模型
pull_models() {
    echo ""
    echo "📥 下载本地大模型..."
    echo "（首次下载需要较长时间，请耐心等待）"
    echo ""
    
    # 基础对话模型
    echo "⬇️  下载 Qwen3-7B (通义千问)..."
    ollama pull qwen3:7b
    
    echo "⬇️  下载 DeepSeek-7B..."
    ollama pull deepseek-r1:7b
    
    # 视觉理解模型
    echo "⬇️  下载 LLaVA-7B (视觉理解)..."
    ollama pull llava:7b
    
    # 代码生成模型
    echo "⬇️  下载 CodeLlama-7B..."
    ollama pull codellama:7b
    
    echo "✅ 模型下载完成"
}

# 创建自定义模型
create_custom_models() {
    echo ""
    echo "🔧 创建自定义宠物AI模型..."
    
    # 宠物健康助手
    cat > /tmp/pet-health.modelfile << 'EOF'
FROM qwen3:7b
SYSTEM """你是一位专业的宠物健康助手，精通犬猫行为学、营养学和常见疾病预防。

请基于用户提供的宠物数据，给出专业的健康分析和建议。

回答原则：
1. 先给出整体健康状况评估
2. 指出潜在风险和注意事项
3. 提供具体、可执行的养护建议
4. 强调严重情况必须建议就医

语气要亲切、专业，像一位经验丰富的兽医顾问。"""
PARAMETER temperature 0.7
PARAMETER top_p 0.9
EOF
    
    ollama create pet-health -f /tmp/pet-health.modelfile
    echo "✅ 宠物健康助手模型创建完成"
    
    # 宠物行为分析师
    cat > /tmp/pet-behavior.modelfile << 'EOF'
FROM qwen3:7b
SYSTEM """你是一位宠物行为学专家，擅长解读犬猫的行为语言。

请基于用户描述或视频分析结果，解读宠物的行为含义和情绪状态。

分析维度：
1. 行为背后的情绪（开心/焦虑/疼痛等）
2. 可能的原因分析
3. 是否需要干预
4. 改善建议

请用通俗易懂的语言，帮助主人更好地理解自己的宠物。"""
PARAMETER temperature 0.8
EOF
    
    ollama create pet-behavior -f /tmp/pet-behavior.modelfile
    echo "✅ 宠物行为分析师模型创建完成"
}

# 启动服务
start_service() {
    echo ""
    echo "🎯 启动 Ollama 服务..."
    
    # 检查服务是否已运行
    if pgrep -x "ollama" > /dev/null; then
        echo "ℹ️  Ollama 服务已在运行"
    else
        ollama serve &
        sleep 3
        echo "✅ Ollama 服务已启动"
    fi
    
    echo ""
    echo "📊 服务状态:"
    ollama list
}

# 主流程
main() {
    install_ollama
    pull_models
    create_custom_models
    start_service
    
    echo ""
    echo "=========================================="
    echo "🎉 安装完成！"
    echo ""
    echo "📖 使用指南:"
    echo "  • 命令行对话: ollama run qwen3:7b"
    echo "  • 宠物健康助手: ollama run pet-health"
    echo "  • 宠物行为分析: ollama run pet-behavior"
    echo ""
    echo "🔗 API端点: http://localhost:11434"
    echo ""
    echo "💡 提示: 运行 'ollama list' 查看所有模型"
    echo "=========================================="
}

main "$@"
