#!/bin/bash
# Camera Helper - 通过已授权的应用捕获摄像头图像

OUTPUT="${1:-/tmp/camera_capture.jpg}"

echo "📸 正在通过 CameraRequest 捕获摄像头图像..."

# 使用 ffmpeg 通过已授权的应用捕获
ffmpeg -f avfoundation -framerate 30 -video_size 640x480 -i "0:none" -vframes 1 -y "$OUTPUT" 2>/dev/null

if [ -f "$OUTPUT" ]; then
    echo "✅ 图像已保存: $OUTPUT"
    ls -lh "$OUTPUT"
else
    echo "❌ 捕获失败"
    exit 1
fi
