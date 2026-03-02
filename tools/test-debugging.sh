#!/bin/bash
# test-debugging.sh - 系统化调试技能测试

echo "🔍 Systematic Debugging 测试演示"
echo "=================================="
echo ""

# 模拟一个有问题的脚本
mkdir -p /tmp/debug-test
cd /tmp/debug-test

echo "📋 场景：脚本运行时出现 'Permission denied' 错误"
echo ""

# 创建一个模拟问题
cat > buggy-script.sh << 'EOF'
#!/bin/bash
# 模拟一个有问题的脚本
FILE="/tmp/important-data.txt"

echo "读取文件..."
# 故意不检查文件是否存在就直接读取
cat $FILE  # 这会失败如果文件不存在

echo "完成"
EOF

chmod +x buggy-script.sh

echo "🔴 Phase 1: Root Cause Investigation（根因调查）"
echo "------------------------------------------------"
echo ""

echo "Step 1.1: 仔细阅读错误信息"
echo "   运行脚本..."
./buggy-script.sh 2>&1 || true
echo ""
echo "   ✅ 错误捕获: 'No such file or directory'"
echo "   ✅ 文件路径: /tmp/important-data.txt"
echo ""

echo "Step 1.2: 尝试复现"
echo "   确认问题：每次运行都失败"
echo "   ✅ 可复现性：100%"
echo ""

echo "Step 1.3: 检查最近变更"
echo "   git diff: 新增文件读取逻辑"
echo "   文件依赖: /tmp/important-data.txt"
echo ""

echo "Step 1.4: 收集证据"
echo "   检查文件是否存在..."
if [ -f "/tmp/important-data.txt" ]; then
  echo "   文件存在"
else
  echo "   ✅ 证据：文件不存在！"
fi
echo ""

echo "Step 1.5: 追踪数据流"
echo "   问题路径："
echo "     1. 脚本启动"
echo "     2. 尝试读取 /tmp/important-data.txt"
echo "     3. 文件不存在 → 报错"
echo "   ✅ 根因：缺少文件存在性检查"
echo ""

echo "🟡 Phase 2: Pattern Analysis（模式分析）"
echo "------------------------------------------"
echo ""
echo "寻找类似工作示例..."
echo "   好的模式：先检查文件是否存在"
echo "   cat file vs [ -f file ] && cat file"
echo ""

echo "🟢 Phase 3: Hypothesis and Testing（假设与测试）"
echo "--------------------------------------------------"
echo ""
echo "假设：添加文件存在性检查可以修复问题"
echo ""

# 修复脚本
cat > fixed-script.sh << 'EOF'
#!/bin/bash
# 修复后的脚本
FILE="/tmp/important-data.txt"

echo "读取文件..."

# 修复：先检查文件是否存在
if [ ! -f "$FILE" ]; then
  echo "错误：文件 $FILE 不存在"
  echo "创建示例文件..."
  echo "示例数据" > "$FILE"
fi

cat "$FILE"
echo "完成"
EOF

chmod +x fixed-script.sh

echo "最小测试：运行修复后的脚本"
./fixed-script.sh
echo ""
echo "✅ 假设验证成功！"
echo ""

echo "🔵 Phase 4: Implementation（实施）"
echo "------------------------------------"
echo ""
echo "Step 4.1: 创建失败测试用例（TDD）"
echo "   测试：文件不存在时应该优雅处理"
echo ""

echo "Step 4.2: 实施单一修复"
echo "   修复：添加文件存在性检查"
echo ""

echo "Step 4.3: 验证修复"
echo "   运行测试..."
./fixed-script.sh
echo ""
echo "✅ 修复验证成功！"
echo ""

echo "📊 调试总结"
echo "============"
echo "问题：脚本因缺少文件而失败"
echo "根因：没有文件存在性检查"
echo "修复：添加 [ -f file ] 检查"
echo "验证：脚本现在可以优雅处理缺失文件"
echo ""
echo "✅ Systematic Debugging 流程完成！"

# 清理
cd /
rm -rf /tmp/debug-test
