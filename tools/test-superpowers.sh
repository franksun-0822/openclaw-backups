#!/bin/bash
# test-demo.sh - 测试 Superpowers Skills 的演示脚本

set -e

echo "🧪 Superpowers Skills 测试演示"
echo "================================"
echo ""

# 模拟一个简单功能的 TDD 流程
echo "📋 测试场景：实现一个简单的验证函数"
echo ""

# 创建测试目录
mkdir -p /tmp/superpowers-test
cd /tmp/superpowers-test

# Step 1: RED - 编写失败测试
echo "🔴 Step 1: RED - 编写失败测试"
cat > validate.test.js << 'EOF'
// 测试：验证函数应该拒绝空字符串
function testValidateEmpty() {
  const result = validateInput('');
  if (result.isValid !== false) {
    throw new Error('❌ FAILED: Empty string should be invalid');
  }
  if (result.error !== 'Input required') {
    throw new Error('❌ FAILED: Error message should be "Input required"');
  }
  console.log('✅ PASSED: Empty string rejected with correct message');
}

// 测试：验证函数应该接受有效输入
function testValidateValid() {
  const result = validateInput('hello');
  if (result.isValid !== true) {
    throw new Error('❌ FAILED: Valid input should be accepted');
  }
  console.log('✅ PASSED: Valid input accepted');
}

// 运行测试
try {
  testValidateEmpty();
} catch (e) {
  console.log(e.message);
  process.exit(1);
}
EOF

echo "   测试文件已创建"
echo "   期望：测试失败（函数不存在）"
echo ""

# 运行测试（应该失败）
echo "📝 运行测试..."
if node validate.test.js 2>&1; then
  echo "   ⚠️ 测试意外通过了（不应该发生）"
else
  echo "   ✅ 确认：测试正确失败（函数不存在）"
fi
echo ""

# Step 2: GREEN - 实现最小代码
echo "🟢 Step 2: GREEN - 实现最小代码"
cat > validate.js << 'EOF'
function validateInput(input) {
  if (!input || input.trim() === '') {
    return { isValid: false, error: 'Input required' };
  }
  return { isValid: true };
}

module.exports = { validateInput };
EOF

# 更新测试文件以导入函数
cat > validate.test.js << 'EOF'
const { validateInput } = require('./validate.js');

// 测试：验证函数应该拒绝空字符串
function testValidateEmpty() {
  const result = validateInput('');
  if (result.isValid !== false) {
    throw new Error('❌ FAILED: Empty string should be invalid');
  }
  if (result.error !== 'Input required') {
    throw new Error('❌ FAILED: Error message should be "Input required"');
  }
  console.log('   ✅ Empty string rejected with correct message');
}

// 测试：验证函数应该接受有效输入
function testValidateValid() {
  const result = validateInput('hello');
  if (result.isValid !== true) {
    throw new Error('❌ FAILED: Valid input should be accepted');
  }
  console.log('   ✅ Valid input accepted');
}

// 测试：验证函数应该拒绝仅空白字符
function testValidateWhitespace() {
  const result = validateInput('   ');
  if (result.isValid !== false) {
    throw new Error('❌ FAILED: Whitespace-only should be invalid');
  }
  console.log('   ✅ Whitespace-only rejected');
}

// 运行所有测试
console.log("📝 运行测试...");
testValidateEmpty();
testValidateValid();
testValidateWhitespace();
console.log("");
console.log("🎉 所有测试通过！");
EOF

echo "   实现文件已创建"
echo ""

# Step 3: 验证 GREEN
echo "🟢 Step 3: 验证 GREEN - 测试通过"
if node validate.test.js; then
  echo ""
  echo "   ✅ GREEN 验证成功"
else
  echo "   ❌ GREEN 验证失败"
  exit 1
fi
echo ""

# Step 4: REFACTOR - 可以在这里重构
echo "🔵 Step 4: REFACTOR - 代码清理"
echo "   当前代码已经足够简洁，无需重构"
echo ""

# Step 5: Verification Before Completion
echo "✅ Step 5: Verification Before Completion"
echo "   验证清单："
echo "   [✓] 测试覆盖空字符串"
echo "   [✓] 测试覆盖有效输入"
echo "   [✓] 测试覆盖空白字符"
echo "   [✓] 所有测试通过"
echo "   [✓] 实现满足测试要求（最小代码）"
echo ""

# 最终验证
echo "📝 最终验证命令输出："
node validate.test.js 2>&1 | grep -E "✅|❌|测试" || true
echo ""

echo "🎉 TDD 流程测试完成！"
echo ""
echo "📊 总结："
echo "   - RED: 测试正确失败（函数不存在）"
echo "   - GREEN: 实现最小代码使测试通过"
echo "   - REFACTOR: 代码已足够简洁"
echo "   - 验证: 所有要求已满足"
echo ""

# 清理
cd /
rm -rf /tmp/superpowers-test
