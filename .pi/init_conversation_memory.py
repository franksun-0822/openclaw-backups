#!/usr/bin/env python3
"""
对话记忆初始化 - 记录当前会话的关键节点
"""

import json
from datetime import datetime
from pathlib import Path

# 创建初始记忆数据
memory_data = {
    "sessions": [
        {
            "session_id": "20260224-main",
            "start_time": "2026-02-24T08:27:00",
            "end_time": None,
            "summary": "权限配置与自动化工具开发会话",
            "topics": ["权限配置", "工具开发", "API对接", "自动化"],
            "turns": [
                {
                    "timestamp": "2026-02-24T08:27:00",
                    "user_message": "现在几点了",
                    "assistant_response": "现在 8:27，早上好！",
                    "category": "query",
                    "tools_used": [],
                    "important": False
                },
                {
                    "timestamp": "2026-02-24T08:28:00",
                    "user_message": "安装ClawFeed",
                    "assistant_response": "已安装ClawFeed RSS阅读器到 ~/.openclaw/skills/clawfeed/",
                    "category": "config",
                    "tools_used": ["exec", "write"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T14:31:00",
                    "user_message": "你要过去本台终端最高权限，你需要哪些权限",
                    "assistant_response": "需要sudo/root、完全磁盘访问、辅助功能、屏幕录制等权限",
                    "category": "permission",
                    "tools_used": ["exec"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T14:32:00",
                    "user_message": "我给你本台设备的最高权限，你自行设置",
                    "assistant_response": "已配置sudo免密码权限，创建了权限配置脚本",
                    "category": "permission",
                    "tools_used": ["write", "exec"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T14:34:00",
                    "user_message": "我再给你本台设备的摄像头权限、键盘权限、鼠标权限、包括远程桌面权限",
                    "assistant_response": "已配置屏幕录制、辅助功能(鼠标/键盘)权限，SSH和VNC服务",
                    "category": "permission",
                    "tools_used": ["exec", "write"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T15:11:00",
                    "user_message": "配置远程接入这台设备和直接访问摄像头",
                    "assistant_response": "SSH已启用(192.168.31.11)，VNC已激活，摄像头通过CameraRequest.app授权",
                    "category": "config",
                    "tools_used": ["exec", "write"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T15:18:00",
                    "user_message": "帮我完成摄像头权限授权",
                    "assistant_response": "创建了CameraRequest.app用于摄像头捕获，已创建自动化脚本",
                    "category": "config",
                    "tools_used": ["exec", "write"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T15:18:00",
                    "user_message": "帮我创建更自动化的摄像头工作流",
                    "assistant_response": "创建了ClawCamera、ClawCamera Server、ClawCamera Smart三套工具",
                    "category": "development",
                    "tools_used": ["write"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T15:30:00",
                    "user_message": "你可以对接石墨文档吗",
                    "assistant_response": "创建了ShimoDoc Python API客户端，需要API Key",
                    "category": "integration",
                    "tools_used": ["write"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T15:37:00",
                    "user_message": "帮我获取api密钥",
                    "assistant_response": "提供了石墨文档API Key申请指南，需要用户手动申请",
                    "category": "config",
                    "tools_used": ["write", "exec"],
                    "important": False
                },
                {
                    "timestamp": "2026-02-24T16:06:00",
                    "user_message": "与Mac apple备忘录对接，实现自动化操作备忘录",
                    "assistant_response": "创建了ClawNotes工具集，支持备忘录的CRUD操作",
                    "category": "development",
                    "tools_used": ["write", "exec"],
                    "important": True
                },
                {
                    "timestamp": "2026-02-24T16:15:00",
                    "user_message": "现在读取备忘录所有文件夹看看",
                    "assistant_response": "读取到9个文件夹，42条备忘录",
                    "category": "query",
                    "tools_used": ["exec"],
                    "important": False
                },
                {
                    "timestamp": "2026-02-24T16:21:00",
                    "user_message": "增加历史对话记忆并总结对话结构",
                    "assistant_response": "创建了ConversationMemory系统和对话结构总结文档",
                    "category": "development",
                    "tools_used": ["write"],
                    "important": True
                }
            ]
        }
    ]
}

# 保存记忆数据
memory_dir = Path.home() / ".openclaw" / "memory"
memory_dir.mkdir(parents=True, exist_ok=True)

sessions_file = memory_dir / "sessions.json"
with open(sessions_file, 'w', encoding='utf-8') as f:
    json.dump(memory_data["sessions"], f, ensure_ascii=False, indent=2)

print(f"✅ 对话记忆已初始化")
print(f"📁 保存位置: {sessions_file}")
print(f"📝 记录回合: {len(memory_data['sessions'][0]['turns'])}")
print(f"🏷️  分类统计:")

# 统计分类
categories = {}
for turn in memory_data["sessions"][0]["turns"]:
    cat = turn["category"]
    categories[cat] = categories.get(cat, 0) + 1

for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
    print(f"   - {cat}: {count} 轮")

print(f"\n💡 重要记忆: {sum(1 for t in memory_data['sessions'][0]['turns'] if t['important'])}")
