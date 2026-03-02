#!/bin/bash
# 摄像头权限授权完成脚本

echo "📸 摄像头权限授权"
echo "=================="
echo ""

# 测试摄像头
OUTPUT=/tmp/camera_final_test.jpg

echo "正在测试摄像头权限..."
if imagesnap -w 2.0 "$OUTPUT" 2>/dev/null; then
    echo "✅ 摄像头权限已授权！"
    echo ""
    echo "捕获的图片："
    ls -lh "$OUTPUT"
    echo ""
    echo "图片信息："
    file "$OUTPUT"
else
    echo "❌ 摄像头权限未授权"
    echo ""
    echo "请完成以下步骤："
    echo "1. 在系统设置 > 隐私与安全性 > 摄像头中"
    echo "2. 找到并勾选 Terminal 应用"
    echo "3. 重新运行此脚本测试"
    exit 1
fi
