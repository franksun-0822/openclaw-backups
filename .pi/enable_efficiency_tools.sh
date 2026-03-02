#!/bin/bash
# 启用命令行效率优化

echo "=========================================="
echo "🚀 启用命令行效率优化"
echo "=========================================="
echo ""

SCRIPT_DIR="$HOME/.openclaw/workspace/.pi"

# 检查工具是否存在
echo "📦 检查工具..."
for tool in clawai ctx qs; do
    if [ -f "$SCRIPT_DIR/$tool" ]; then
        echo "  ✅ $tool"
    else
        echo "  ❌ $tool 不存在"
    fi
done

echo ""
echo "🔧 配置环境..."

# 添加到 PATH
SHELL_RC="$HOME/.zshrc"
if [ -f "$HOME/.bashrc" ]; then
    SHELL_RC="$HOME/.bashrc"
fi

# 检查是否已在 PATH
if grep -q "$SCRIPT_DIR" "$SHELL_RC" 2>/dev/null; then
    echo "  ✅ PATH 已配置"
else
    echo "" >> "$SHELL_RC"
    echo "# OpenClaw 工具路径" >> "$SHELL_RC"
    echo 'export PATH="'$SCRIPT_DIR':$PATH"' >> "$SHELL_RC"
    echo "  ✅ PATH 已添加到 $SHELL_RC"
fi

# 创建快捷别名
echo "" >> "$SHELL_RC"
echo "# OpenClaw 工具快捷别名" >> "$SHELL_RC"

if ! grep -q "alias ai=" "$SHELL_RC" 2>/dev/null; then
    echo 'alias ai="clawai"' >> "$SHELL_RC"
    echo "  ✅ 添加别名: ai = clawai"
fi

# 添加命令提示
echo "" >> "$SHELL_RC"
echo "# OpenClaw 工具使用提示" >> "$SHELL_RC"
echo 'echo ""' >> "$SHELL_RC"
echo 'echo "🚀 快捷命令: ai [问题] | ctx [save/restore] | qs [create]"' >> "$SHELL_RC"
echo 'echo ""' >> "$SHELL_RC"

echo ""
echo "📚 工具说明:"
echo ""
echo "1. ClawAI (clawai/ai)"
echo "   ai ask '问题'        - 直接问AI"
echo "   ai code '描述'       - 生成代码"
echo "   ai review file.py    - 代码审查"
echo "   ai clip '问题'       - 读取剪贴板询问"
echo ""
echo "2. SmartContext (ctx)"
echo "   ctx save name        - 保存当前上下文"
echo "   ctx restore name     - 恢复上下文"
echo "   ctx list             - 列出所有上下文"
echo ""
echo "3. QuickStart (qs)"
echo "   qs create python app - 创建Python项目"
echo "   qs create web site   - 创建Web项目"
echo "   qs list              - 列出模板"
echo ""

echo "=========================================="
echo "✅ 配置完成!"
echo "=========================================="
echo ""
echo "🔄 请运行以下命令使配置生效:"
echo "   source $SHELL_RC"
echo ""
echo "🎯 然后尝试:"
echo "   ai ask '你好'"
echo "   qs list"
echo ""
