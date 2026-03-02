#!/usr/bin/env python3
"""
设置每天晚上9点自动同步Cubox文章到Obsidian
使用macOS launchd
"""

import os
import subprocess
from pathlib import Path

PLIST_CONTENT = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.openclaw.cuboxsync</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>/Users/sunhongliang/.openclaw/workspace/.pi/cubox_sync_cron.sh</string>
    </array>
    
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>21</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    
    <key>StandardOutPath</key>
    <string>/Users/sunhongliang/.openclaw/logs/cubox_cron.log</string>
    
    <key>StandardErrorPath</key>
    <string>/Users/sunhongliang/.openclaw/logs/cubox_cron_error.log</string>
    
    <key>RunAtLoad</key>
    <false/>
</dict>
</plist>'''

def main():
    print("=" * 50)
    print("📱 Cubox 自动同步设置")
    print("=" * 50)
    print()
    
    # 确保日志目录存在
    log_dir = Path.home() / ".openclaw/logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # 创建Plist文件
    plist_path = Path.home() / "Library/LaunchAgents/com.openclaw.cuboxsync.plist"
    plist_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(plist_path, 'w') as f:
        f.write(PLIST_CONTENT)
    
    print(f"✅ Plist文件已创建: {plist_path}")
    
    # 卸载旧的（如果存在）
    subprocess.run(['launchctl', 'unload', str(plist_path)], capture_output=True)
    
    # 加载新的
    result = subprocess.run(['launchctl', 'load', str(plist_path)], capture_output=True, text=True)
    
    if result.returncode == 0:
        print()
        print("✅ 自动同步已启用")
        print()
        print("📅 同步时间: 每天晚上 21:00 (9点)")
        print("📝 日志文件: /Users/sunhongliang/.openclaw/logs/cubox_cron.log")
        print("❌ 错误日志: /Users/sunhongliang/.openclaw/logs/cubox_cron_error.log")
        print()
        print("📋 管理命令:")
        print("  查看状态: launchctl list | grep cuboxsync")
        print("  手动运行: launchctl start com.openclaw.cuboxsync")
        print(f"  停止同步: launchctl unload {plist_path}")
        print(f"  重新加载: launchctl unload {plist_path} && launchctl load {plist_path}")
    else:
        print()
        print("⚠️  自动加载可能需要手动授权")
        print(f"请运行: launchctl load {plist_path}")
        if result.stderr:
            print(f"错误信息: {result.stderr}")
    
    print()
    print("=" * 50)
    print()
    print("🔍 同步配置:")
    print("  - 源: Cubox收藏")
    print("  - 目标: Obsidian (Cubox 导入/🤖 智能分类)")
    print("  - 时间: 每天 21:00")
    print("  - 去重: ✅ URL哈希去重")
    print("  - 分类: ✅ 精确匹配到现有主题")
    print("  - 其他类别: ❌ 无")
    print()

if __name__ == '__main__':
    main()
