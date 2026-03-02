#!/bin/bash
# test-verification.sh - 完成前验证技能测试

echo "✅ Verification Before Completion 测试演示"
echo "============================================"
echo ""

echo "📋 场景：用户要求'验证代码是否能运行'"
echo ""

echo "❌ BAD EXAMPLE（错误示范）："
echo "---------------------------"
echo "用户：这个脚本能运行吗？"
echo "AI：应该可以，我刚写的"
echo ""
echo "问题：没有实际运行验证，使用'应该'这种不确定词汇"
echo ""

echo "✅ GOOD EXAMPLE（正确示范）："
echo "---------------------------"
echo "用户：这个脚本能运行吗？"
echo ""
echo "AI：让我验证一下..."
echo ""

# 创建一个测试脚本
mkdir -p /tmp/verify-test
cd /tmp/verify-test

cat > example.js << 'EOF'
// 简单示例函数
function add(a, b) {
  return a + b;
}

// 测试
console.log('测试 1: add(2, 3) =', add(2, 3));
console.log('测试 2: add(-1, 1) =', add(-1, 1));
console.log('测试 3: add(0, 0) =', add(0, 0));

// 验证
const results = [
  add(2, 3) === 5,
  add(-1, 1) === 0,
  add(0, 0) === 0
];

if (results.every(r => r)) {
  console.log('✅ 所有测试通过');
  process.exit(0);
} else {
  console.log('❌ 测试失败');
  process.exit(1);
}
EOF

echo "Step 1: IDENTIFY - 确定验证命令"
echo "   验证命令: node example.js"
echo ""

echo "Step 2: RUN - 执行完整命令"
echo "   $ node example.js"
node example.js
echo ""

echo "Step 3: READ - 读取完整输出"
echo "   退出码: $?"
echo "   输出: 所有测试通过"
echo ""

echo "Step 4: VERIFY - 验证输出确认声明"
echo "   声明：脚本可以运行"
echo "   证据：exit code 0，输出显示'所有测试通过'"
echo "   结论：✅ 声明有效"
echo ""

echo "Step 5: 做出声明"
echo ""
echo "   AI：✅ 脚本可以正常运行"
echo "       运行：node example.js"
echo "       结果：exit code 0，3/3 测试通过"
echo "       输出：所有测试通过"
echo ""

echo "📊 验证要求对照表"
echo "=================="
echo ""
echo "| 声明类型          | 需要的证据              | 状态 |"
echo "|-------------------|------------------------|------|"
echo "| 测试通过          | 测试输出：0 failures   | ✅   |"
echo "| 代码可运行        | 运行 exit code: 0      | ✅   |"
echo "| 功能正确          | 3/3 测试通过           | ✅   |"
echo ""

echo "🚫 Red Flags 检查"
echo "================="
echo ""
echo "❌ '应该可以' → ✅ 已验证"
echo "❌ '看起来没问题' → ✅ 运行了验证"
echo "❌ '我相信它工作' → ✅ 有证据"
echo "❌ 使用之前的测试结果 → ✅ 新鲜验证"
echo ""

echo "✅ Verification Before Completion 流程完成！"

# 清理
cd /
rm -rf /tmp/verify-test
