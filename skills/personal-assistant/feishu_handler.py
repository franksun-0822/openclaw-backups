#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞书消息处理器 - 招财个人助理入口

部署方式:
1. 将此文件配置为 OpenClaw 的消息处理器
2. 配置飞书通道
3. 启动服务
"""

import sys
import os
import json

# 添加技能目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from personal_assistant import PersonalAssistant

# 配置：只允许特定用户访问（你的飞书用户ID）
ALLOWED_USERS = [
    "ou_b7bbaf79859dcb6c3f7c9341030d5168",  # 你的用户ID
]

def handle_feishu_message(event_data: dict) -> str:
    """
    处理飞书消息事件
    
    Args:
        event_data: 飞书事件数据，包含:
            - sender: 发送者信息
            - message: 消息内容
            - chat_id: 聊天ID
            
    Returns:
        回复内容
    """
    # 提取用户信息
    sender_id = event_data.get("sender", {}).get("sender_id", {}).get("user_id", "")
    message_content = event_data.get("message", {}).get("content", "")
    
    # 验证用户（个人助理只服务特定用户）
    if sender_id not in ALLOWED_USERS:
        return "🐾 抱歉，这是私人助理，只为主人服务。"
    
    # 解析消息内容（飞书消息通常是JSON字符串）
    try:
        content_obj = json.loads(message_content)
        text = content_obj.get("text", "").strip()
    except:
        text = message_content.strip()
    
    # 初始化助理并处理消息
    assistant = PersonalAssistant()
    reply = assistant.process(text, user_id=sender_id)
    
    return reply


# OpenClaw 集成入口
def main():
    """
    OpenClaw 调用入口
    
    在 OpenClaw 配置中设置为消息处理器:
    {
      "messages": {
        "handlers": {
          "feishu": {
            "script": "/path/to/feishu_handler.py"
          }
        }
      }
    }
    """
    # 从环境变量或标准输入读取事件数据
    if len(sys.argv) > 1:
        event_data = json.loads(sys.argv[1])
    else:
        event_data = json.load(sys.stdin)
    
    reply = handle_feishu_message(event_data)
    print(reply)


# 测试入口
if __name__ == "__main__":
    # 测试模式
    if len(sys.argv) > 1:
        # 直接测试命令
        test_message = ' '.join(sys.argv[1:])
        assistant = PersonalAssistant()
        print(assistant.process(test_message))
    else:
        # OpenClaw 集成模式
        main()
