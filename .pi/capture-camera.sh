#!/bin/bash
# AI 助手摄像头捕获脚本
# 用于测试和捕获摄像头图像

OUTPUT_PATH="${1:-/tmp/camera_capture.jpg}"

echo "📸 摄像头捕获测试"
echo "=================="
echo ""

# 方法 1: imagesnap
if command -v imagesnap > /dev/null 2>&1; then
    echo "使用 imagesnap 捕获..."
    imagesnap -w 2.0 "$OUTPUT_PATH" 2>&1
    if [ -f "$OUTPUT_PATH" ]; then
        echo "✅ 捕获成功: $OUTPUT_PATH"
        ls -lh "$OUTPUT_PATH"
        exit 0
    fi
fi

# 方法 2: ffmpeg
if command -v ffmpeg > /dev/null 2>&1; then
    echo "使用 ffmpeg 捕获..."
    # 尝试列出视频设备
    ffmpeg -f avfoundation -list_devices true -i "" 2>&1 | grep -i "camera\|video" | head -10
    
    # 尝试捕获
    ffmpeg -f avfoundation -i "0" -vframes 1 -y "$OUTPUT_PATH" 2>&1
    if [ -f "$OUTPUT_PATH" ]; then
        echo "✅ 捕获成功: $OUTPUT_PATH"
        ls -lh "$OUTPUT_PATH"
        exit 0
    fi
fi

# 方法 3: 使用 AppleScript 触发 Photo Booth
# 这需要 GUI 权限，但可能触发摄像头授权对话框
echo "尝试通过 AppleScript 触发摄像头..."
osascript << 'EOF' 2>&1
tell application "Photo Booth"
    activate
    delay 2
end tell
delay 1
tell application "System Events"
    keystroke "3" using command down
    delay 1
end tell
EOF

echo ""
echo "⚠️  摄像头捕获失败"
echo "可能原因："
echo "   1. 没有摄像头硬件"
echo "   2. 摄像头被其他应用占用"
echo "   3. 缺少摄像头权限（需要通过 GUI 应用首次申请）"
echo ""
echo "建议操作："
echo "   1. 手动打开 Photo Booth 或 FaceTime 触发权限申请"
echo "   2. 系统设置 > 隐私与安全性 > 摄像头"
echo "   3. 添加并授权 Terminal 或相关应用"
