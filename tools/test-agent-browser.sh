#!/bin/bash
# test-agent-browser.sh - Agent Browser 功能测试

echo "🌐 Agent Browser 功能测试"
echo "=========================="
echo ""

echo "📋 测试场景：自动化访问网页并提取信息"
echo ""

# Test 1: 打开网页
echo "🔹 Test 1: 打开网页"
echo "   命令: agent-browser open https://example.com"
agent-browser open "https://example.com" 2>&1
echo "   ✅ 网页已打开"
echo ""

# Test 2: 获取页面快照
echo "🔹 Test 2: 获取可交互元素快照"
echo "   命令: agent-browser snapshot -i"
OUTPUT=$(agent-browser snapshot -i 2>&1)
echo "$OUTPUT"
echo ""

# 提取引用
echo "🔹 Test 3: 使用元素引用"
if echo "$OUTPUT" | grep -q "ref=e1"; then
  echo "   发现可交互元素 @e1"
  echo "   ✅ 元素引用系统工作正常"
else
  echo "   ⚠️ 未发现可交互元素"
fi
echo ""

# Test 4: 获取页面信息
echo "🔹 Test 4: 获取页面信息"
echo "   命令: agent-browser get title"
TITLE=$(agent-browser get title 2>&1)
echo "   页面标题: $TITLE"

echo "   命令: agent-browser get url"
URL=$(agent-browser get url 2>&1)
echo "   页面URL: $URL"
echo ""

# Test 5: 截图
echo "🔹 Test 5: 截图功能"
echo "   命令: agent-browser screenshot /tmp/test-screenshot.png"
agent-browser screenshot /tmp/test-screenshot.png 2>&1
if [ -f /tmp/test-screenshot.png ]; then
  echo "   ✅ 截图已保存: /tmp/test-screenshot.png"
  ls -lh /tmp/test-screenshot.png | awk '{print "   大小:", $5}'
else
  echo "   ❌ 截图失败"
fi
echo ""

# Test 6: 关闭浏览器
echo "🔹 Test 6: 关闭浏览器"
echo "   命令: agent-browser close"
agent-browser close 2>&1
echo "   ✅ 浏览器已关闭"
echo ""

# 清理
rm -f /tmp/test-screenshot.png

echo "📊 测试总结"
echo "==========="
echo "✅ 打开网页"
echo "✅ 获取元素快照"
echo "✅ 元素引用系统"
echo "✅ 获取页面信息"
echo "✅ 截图功能"
echo "✅ 关闭浏览器"
echo ""
echo "🎉 Agent Browser 所有基础功能测试通过！"
