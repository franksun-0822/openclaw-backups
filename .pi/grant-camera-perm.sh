#!/bin/bash
# 摄像头权限授权辅助脚本

echo "📸 摄像头权限授权指南"
echo "======================"
echo ""
echo "由于 macOS 安全限制，需要手动授权摄像头权限给终端应用。"
echo ""
echo "请按以下步骤操作："
echo ""
echo "1. 打开 系统设置 > 隐私与安全性 > 摄像头"
echo ""
echo "2. 在列表中找到以下应用并勾选："
echo "   ☑️ Terminal (或 iTerm)"
echo ""
echo "3. 重新运行摄像头测试："
echo "   imagesnap /tmp/test.jpg"
echo ""

# 打开系统设置的摄像头权限页面
open "x-apple.systempreferences:com.apple.preference.security?Privacy_Camera"
