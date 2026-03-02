#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw 飞书消息处理器 - 招财个人助理入口

将此文件配置为 OpenClaw 的 feishu 消息处理器
"""

import sys
import os
import json

# 添加个人助理路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'skills', 'personal-assistant'))

try:
    from personal_assistant import PersonalAssistant
except ImportError as e:
    print(f"❌ 导入个人助理失败: {e}")
    sys.exit(1)

# 允许的用户列表（你的飞书ID）
ALLOWED_USERS = [
    "ou_b7bbaf79859dcb6c3f7c9341030d5168",
]

def handle_message(event_data: dict) -> str:
    """
    处理飞书消息
    
    Args:
        event_data: 飞书事件数据
        
    Returns:
        回复文本
    """
    # 提取消息信息
    message = event_data.get("message", {})
    sender = event_data.get("sender", {})
    
    # 获取用户ID
    sender_id = sender.get("sender_id", {}).get("user_id", "")
    
    # 验证用户
    if sender_id not in ALLOWED_USERS:
        return "🐾 抱歉，这是私人助理，只为主人服务。"
    
    # 解析消息内容
    msg_type = message.get("msg_type", "")
    content_str = message.get("content", "{}")
    
    try:
        content = json.loads(content_str)
    except:
        content = {}
    
    # 提取文本
    if msg_type == "text":
        text = content.get("text", "").strip()
    else:
        return "🐾 暂不支持非文本消息，请发送文字。"
    
    # 初始化个人助理并处理
    assistant = PersonalAssistant()
    reply = assistant.process(text, user_id=sender_id)
    
    return reply


def main():
    """主入口 - 从 stdin 读取事件数据"""
    try:
        # 读取输入
        if len(sys.argv) > 1:
            event_data = json.loads(sys.argv[1])
        else:
            event_data = json.load(sys.stdin)
        
        # 处理并输出
        reply = handle_message(event_data)
        print(reply)
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 处理错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
