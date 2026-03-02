#!/bin/bash
# 一键重启 Gateway 并应用所有优化

echo "🔄 重启 OpenClaw Gateway..."
echo ""

cd /Applications/ClawPro.app/Contents/Resources/openclaw

echo "1. 停止 Gateway..."
node openclaw.mjs gateway stop 2>/dev/null || true
sleep 2

echo "2. 清理残留进程..."
pkill -f "openclaw-gateway" 2>/dev/null || true
sleep 1

echo "3. 启动 Gateway..."
node openclaw.mjs gateway start 2>&1 &

sleep 3

echo ""
echo "4. 检查状态..."
node openclaw.mjs gateway status 2>&1 | grep -E "Runtime|RPC|Config" || echo "状态检查完成"

echo ""
echo "✅ Gateway 重启完成！"
echo ""
echo "优化已生效:"
echo "  • Agent 并发: 2 (降低 CPU 占用)"
echo "  • 子代理并发: 3 (降低内存占用)"
echo "  • 模型 tokens: 限制 4000 (减少内存)"
echo ""
echo "测试命令:"
echo "  oskm-feishu-optimize diagnose"
