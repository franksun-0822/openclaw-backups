#!/bin/bash
# macOS 远程接入 + 摄像头配置脚本
# 配置 SSH + VNC 远程接入，以及摄像头访问

set -e

echo "=========================================="
echo "远程接入 + 摄像头配置向导"
echo "=========================================="
echo ""

# 获取本机 IP
IP=$(python3 -c "import socket; print(socket.gethostbyname(socket.gethostname()))" 2>/dev/null || echo "未知")
echo "📍 本机 IP: $IP"
echo ""

# ====================
# 1. 配置 SSH 远程登录
# ====================
echo "[1/4] 配置 SSH 远程登录..."

# 启用 SSH 服务
sudo launchctl load -w /System/Library/LaunchDaemons/com.apple.sshd.plist 2>/dev/null || echo "SSH 服务已加载或不可用"

# 检查 SSH 配置
if [ ! -f /etc/ssh/sshd_config ]; then
    echo "⚠️  SSH 配置文件不存在"
else
    echo "✅ SSH 配置文件存在"
fi

# 检查是否允许远程登录
# 注意：在 macOS 上需要通过系统偏好设置开启
echo ""
echo "⚠️  重要：需要通过 GUI 开启远程登录"
echo "   系统设置 > 通用 > 共享 > 远程登录"
echo "   添加允许访问的用户"
echo ""

# ====================
# 2. 配置 VNC/屏幕共享
# ====================
echo "[2/4] 配置 VNC/屏幕共享..."

# 启用屏幕共享服务
sudo launchctl load -w /System/Library/LaunchDaemons/com.apple.screensharing.plist 2>/dev/null || echo "屏幕共享服务已加载或不可用"

# 配置屏幕共享权限
sudo defaults write /Library/Preferences/com.apple.screensharing VNCEnabled -bool true 2>/dev/null || true

# 检查 VNC 密码
if [ -f /Library/Preferences/com.apple.RemoteManagement.plist ]; then
    echo "✅ 远程管理配置存在"
fi

echo ""
echo "⚠️  重要：需要通过 GUI 开启屏幕共享"
echo "   系统设置 > 通用 > 共享 > 屏幕共享"
echo "   启用'屏幕共享'并设置访问密码"
echo ""

# ====================
# 3. 配置摄像头访问
# ====================
echo "[3/4] 配置摄像头访问..."

# 安装 imagesnap（如果未安装）
if ! command -v imagesnap &> /dev/null; then
    echo "正在安装 imagesnap..."
    brew install imagesnap 2>/dev/null || echo "⚠️  请手动运行: brew install imagesnap"
fi

# 创建摄像头测试脚本
cat > /tmp/test_camera.sh << 'EOF'
#!/bin/bash
# 摄像头测试脚本

echo "正在测试摄像头..."
if command -v imagesnap &> /dev/null; then
    imagesnap /tmp/camera_test.jpg 2>&1
    if [ -f /tmp/camera_test.jpg ]; then
        echo "✅ 摄像头测试成功，图片保存至 /tmp/camera_test.jpg"
        ls -lh /tmp/camera_test.jpg
    else
        echo "❌ 摄像头测试失败，可能需要权限授权"
    fi
else
    echo "imagesnap 未安装，尝试使用 ffmpeg..."
    if command -v ffmpeg &> /dev/null; then
        ffmpeg -f avfoundation -i "default" -vframes 1 /tmp/camera_test.jpg 2>&1
        if [ -f /tmp/camera_test.jpg ]; then
            echo "✅ 摄像头测试成功（ffmpeg）"
        else
            echo "❌ 摄像头测试失败"
        fi
    fi
fi
EOF
chmod +x /tmp/test_camera.sh

echo ""
echo "⚠️  摄像头权限说明："
echo "   macOS 要求摄像头权限必须在 GUI 应用中首次使用时申请"
echo "   终端无法直接请求摄像头权限"
echo "   建议：使用 Photo Booth 或 FaceTime 触发权限申请"
echo ""

# ====================
# 4. 配置防火墙
# ====================
echo "[4/4] 配置防火墙..."

# 检查防火墙状态
FW_STATE=$(sudo /usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate 2>/dev/null | grep -o "enabled\|disabled" || echo "unknown")
echo "当前防火墙状态: $FW_STATE"

if [ "$FW_STATE" = "enabled" ]; then
    # 允许 SSH
    sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /usr/sbin/sshd 2>/dev/null || true
    # 允许屏幕共享
    sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /System/Library/CoreServices/RemoteManagement/AppleVNCServer.bundle/Contents/MacOS/AppleVNCServer 2>/dev/null || true
    echo "✅ 已添加 SSH 和 VNC 到防火墙例外"
fi

# ====================
# 5. 生成访问信息
# ====================
echo ""
echo "=========================================="
echo "远程接入配置完成！"
echo "=========================================="
echo ""
echo "📍 设备 IP: $IP"
echo ""
echo "🔐 SSH 访问:"
echo "   ssh $(whoami)@$IP"
echo ""
echo "🖥️  VNC 访问:"
echo "   在 VNC 客户端中输入: vnc://$IP"
echo "   或使用 macOS 屏幕共享: afp://$IP"
echo ""
echo "📸 摄像头测试:"
echo "   bash /tmp/test_camera.sh"
echo ""
echo "⚠️  重要提醒："
echo "   1. 确保在系统设置中开启了'远程登录'和'屏幕共享'"
echo "   2. 摄像头权限需要通过 GUI 应用首次使用时申请"
echo "   3. 建议设置强密码和防火墙规则"
echo "   4. 公共网络环境下请使用 VPN"
echo ""

# 打开系统设置的共享面板
open "x-apple.systempreferences:com.apple.preferences.sharing"
