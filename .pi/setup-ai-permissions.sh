#!/bin/bash
# macOS AI Assistant 权限配置脚本
# 请在终端手动执行此脚本
# 执行前请确保理解每个权限的风险

echo "=========================================="
echo "AI Assistant 权限配置向导"
echo "=========================================="
echo ""
echo "⚠️  警告：这些权限将允许AI助手："
echo "   - 查看摄像头画面"
echo "   - 控制键盘和鼠标"
echo "   - 远程查看/控制屏幕"
echo ""
echo "请确认你信任此AI助手，然后继续。"
echo ""

# 1. 检查管理员权限
if ! sudo -n true 2>/dev/null; then
    echo "请输入管理员密码（首次需要）："
    sudo -v
fi

# 2. 配置 sudo 免密码
echo ""
echo "[1/5] 配置 sudo 免密码权限..."
cat << 'EOF' | sudo tee /etc/sudoers.d/openclaw-ai
# AI Assistant Sudo Configuration
sunhongliang ALL=(ALL) NOPASSWD: ALL
EOF
sudo chmod 0440 /etc/sudoers.d/openclaw-ai
echo "✅ Sudo 配置完成"

# 3. 打开系统设置引导
echo ""
echo "[2/5] 请在系统设置中授权以下权限："
echo ""
echo "🔴 完全磁盘访问："
echo "   系统设置 > 隐私与安全性 > 完全磁盘访问"
echo "   添加：Terminal 或 iTerm"
echo ""
echo "🔴 辅助功能（键盘+鼠标控制）："
echo "   系统设置 > 隐私与安全性 > 辅助功能"
echo "   添加：Terminal 或 iTerm"
echo ""
echo "🔴 屏幕录制（远程桌面）："
echo "   系统设置 > 隐私与安全性 > 屏幕录制"
echo "   添加：Terminal 或 iTerm"
echo ""
echo "🔴 摄像头："
echo "   系统设置 > 隐私与安全性 > 摄像头"
echo "   添加：Terminal 或 iTerm"
echo ""

# 4. 检查 OpenClaw
echo "[3/5] 检查 OpenClaw Gateway..."
if pgrep -f "openclaw" > /dev/null; then
    echo "✅ OpenClaw 正在运行"
else
    echo "⚠️  OpenClaw 未运行，请启动：openclaw gateway"
fi

# 5. 测试权限
echo ""
echo "[4/5] 测试 sudo 权限..."
if sudo -n echo "Sudo OK" > /dev/null 2>&1; then
    echo "✅ Sudo 免密码已生效"
else
    echo "❌ Sudo 配置失败"
fi

echo ""
echo "=========================================="
echo "配置完成！"
echo "=========================================="
echo ""
echo "下一步："
echo "1. 打开 系统设置 > 隐私与安全性"
echo "2. 按上述指引添加各项权限"
echo "3. 重启 OpenClaw Gateway"
echo ""
echo "注意：每次添加隐私权限后，可能需要重启相关应用。"

# 打开系统设置
open "x-apple.systempreferences:com.apple.preference.security"
