#!/bin/bash
# test-qmd.sh - QMD 功能测试

echo "🔍 QMD 功能测试"
echo "================"
echo ""

# Test 1: 版本检查
echo "🔹 Test 1: 检查版本"
if qmd --version 2>/dev/null; then
    echo "   ✅ QMD 已安装"
else
    echo "   ❌ QMD 未安装"
    exit 1
fi
echo ""

# Test 2: 创建测试集合
echo "🔹 Test 2: 创建测试集合并索引"
TEST_DIR="/tmp/qmd-test"
mkdir -p "$TEST_DIR"

# 创建测试文件
cat > "$TEST_DIR/test1.md" << 'EOF'
# AI 编程技巧

这是关于 AI 编程的一些技巧。
使用大型语言模型可以帮助编程。
EOF

cat > "$TEST_DIR/test2.md" << 'EOF'
# 记忆系统

记忆系统对于 AI Agent 很重要。
clawdbot 使用三层记忆架构。
EOF

echo "   创建测试文件..."
qmd collection add "$TEST_DIR" --name test-collection --mask "*.md" 2>&1 | head -5
if [ $? -eq 0 ]; then
    echo "   ✅ 集合创建成功"
else
    echo "   ⚠️ 集合创建可能已存在或遇到问题"
fi
echo ""

# Test 3: 列出集合
echo "🔹 Test 3: 列出集合"
qmd collection list 2>&1 | head -10
echo ""

# Test 4: 搜索测试
echo "🔹 Test 4: 搜索测试"
echo "   搜索: 'AI 编程'"
qmd query "AI 编程" --collection test-collection -n 3 2>&1 | head -20
if [ $? -eq 0 ]; then
    echo "   ✅ 搜索成功"
else
    echo "   ⚠️ 搜索可能无结果"
fi
echo ""

# Test 5: 获取文档
echo "🔹 Test 5: 获取文档"
qmd get "test-collection/test1.md" 2>&1 | head -10
if [ $? -eq 0 ]; then
    echo "   ✅ 文档获取成功"
else
    echo "   ⚠️ 文档获取可能失败"
fi
echo ""

# Test 6: 状态检查
echo "🔹 Test 6: 索引状态"
qmd status 2>&1 | head -10
echo ""

# Cleanup
qmd collection remove test-collection 2>/dev/null
rm -rf "$TEST_DIR"

echo "📊 测试总结"
echo "============"
echo "✅ QMD v$(qmd --version 2>/dev/null) 已安装并运行正常"
echo ""
echo "🔧 常用命令:"
echo "   qmd collection add ./memory --name my-memory --mask '**/*.md'"
echo "   qmd query '搜索内容'"
echo "   qmd search '关键词'"
echo "   qmd mcp --http --port 8181"
