#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信对话AI记录器 - WeChat Conversation AI Recorder
智能分析微信聊天记录，生成摘要、情绪分析、关键信息提取
"""

import json
import re
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from collections import defaultdict
import sqlite3


class WeChatRecorder:
    def __init__(self, data_dir: str = "~/.wechat_records"):
        self.data_dir = os.path.expanduser(data_dir)
        os.makedirs(self.data_dir, exist_ok=True)
        self.db_path = os.path.join(self.data_dir, "conversations.db")
        self._init_db()
        
    def _init_db(self):
        """初始化SQLite数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 聊天记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_name TEXT NOT NULL,
                sender TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                msg_type TEXT DEFAULT 'text',
                is_me BOOLEAN DEFAULT 0
            )
        ''')
        
        # 聊天对象表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                type TEXT DEFAULT 'private',
                last_message_time DATETIME,
                message_count INTEGER DEFAULT 0
            )
        ''')
        
        # AI分析结果表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ai_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_name TEXT NOT NULL,
                analysis_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                summary TEXT,
                sentiment TEXT,
                key_topics TEXT,
                action_items TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        
    def import_from_txt(self, file_path: str, chat_name: str = None):
        """从文本文件导入聊天记录
        
        支持格式示例:
        2024-01-15 10:30:45 张三: 你好啊
        2024-01-15 10:31:02 李四: 你好，有什么事吗？
        """
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            return
            
        if chat_name is None:
            chat_name = os.path.basename(file_path).split('.')[0]
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 正则匹配时间、发送者、内容
        pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+([^:]+):\s+(.*)'
        
        count = 0
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                    
                match = re.match(pattern, line)
                if match:
                    timestamp_str, sender, content = match.groups()
                    timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                    
                    cursor.execute('''
                        INSERT INTO messages (chat_name, sender, content, timestamp)
                        VALUES (?, ?, ?, ?)
                    ''', (chat_name, sender.strip(), content.strip(), timestamp))
                    count += 1
                    
        conn.commit()
        
        # 更新聊天对象统计
        cursor.execute('''
            INSERT INTO chats (name, last_message_time, message_count)
            VALUES (?, datetime('now'), ?)
            ON CONFLICT(name) DO UPDATE SET
                last_message_time = excluded.last_message_time,
                message_count = chats.message_count + excluded.message_count
        ''', (chat_name, count))
        
        conn.commit()
        conn.close()
        
        print(f"✅ 成功导入 {count} 条消息到 '{chat_name}'")
        return count
        
    def import_from_json(self, file_path: str):
        """从JSON文件导入聊天记录"""
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            return
            
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        count = 0
        for msg in data.get('messages', []):
            cursor.execute('''
                INSERT INTO messages (chat_name, sender, content, timestamp, msg_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                msg.get('chat_name', 'unknown'),
                msg.get('sender', 'unknown'),
                msg.get('content', ''),
                msg.get('timestamp', datetime.now()),
                msg.get('type', 'text')
            ))
            count += 1
            
        conn.commit()
        conn.close()
        
        print(f"✅ 成功导入 {count} 条消息")
        return count
        
    def get_chat_list(self) -> List[Dict]:
        """获取所有聊天对象列表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, type, last_message_time, message_count
            FROM chats
            ORDER BY last_message_time DESC
        ''')
        
        chats = []
        for row in cursor.fetchall():
            chats.append({
                'name': row[0],
                'type': row[1],
                'last_message_time': row[2],
                'message_count': row[3]
            })
            
        conn.close()
        return chats
        
    def get_messages(self, chat_name: str, limit: int = 100, offset: int = 0) -> List[Dict]:
        """获取指定聊天的消息"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM messages
            WHERE chat_name = ?
            ORDER BY timestamp DESC
            LIMIT ? OFFSET ?
        ''', (chat_name, limit, offset))
        
        messages = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return messages
        
    def generate_summary(self, chat_name: str, days: int = 7) -> Dict:
        """生成聊天摘要"""
        messages = self.get_messages(chat_name, limit=500)
        
        if not messages:
            return {"error": "没有消息记录"}
            
        # 基础统计
        total_msgs = len(messages)
        senders = defaultdict(int)
        daily_counts = defaultdict(int)
        
        for msg in messages:
            senders[msg['sender']] += 1
            day = msg['timestamp'][:10] if isinstance(msg['timestamp'], str) else msg['timestamp'].strftime('%Y-%m-%d')
            daily_counts[day] += 1
            
        # 找出最活跃日期
        most_active_day = max(daily_counts.items(), key=lambda x: x[1])
        
        # 消息类型统计
        msg_types = defaultdict(int)
        for msg in messages:
            msg_types[msg.get('msg_type', 'text')] += 1
            
        summary = {
            "chat_name": chat_name,
            "analysis_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "period_days": days,
            "total_messages": total_msgs,
            "unique_senders": len(senders),
            "sender_distribution": dict(senders),
            "most_active_day": most_active_day[0],
            "most_active_count": most_active_day[1],
            "message_types": dict(msg_types),
            "average_daily": total_msgs // len(daily_counts) if daily_counts else 0
        }
        
        return summary
        
    def ai_analyze(self, chat_name: str) -> Dict:
        """AI分析聊天内容（模拟，实际可接入AI API）"""
        messages = self.get_messages(chat_name, limit=100)
        
        if not messages:
            return {"error": "没有消息记录"}
            
        # 提取所有文本
        all_text = " ".join([msg['content'] for msg in messages])
        
        # 关键词提取（简单实现）
        keywords = self._extract_keywords(all_text)
        
        # 情绪分析（简单实现）
        sentiment = self._simple_sentiment_analysis(messages)
        
        # 提取可能的待办事项
        action_items = self._extract_action_items(messages)
        
        analysis = {
            "chat_name": chat_name,
            "analysis_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "summary": f"本聊天共 {len(messages)} 条消息，主要涉及: {', '.join(keywords[:5])}",
            "sentiment": sentiment,
            "key_topics": keywords[:10],
            "action_items": action_items
        }
        
        # 保存到数据库
        self._save_analysis(analysis)
        
        return analysis
        
    def _extract_keywords(self, text: str) -> List[str]:
        """简单关键词提取"""
        # 常见的无意义词
        stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        
        # 分词并统计
        words = re.findall(r'[\u4e00-\u9fa5]{2,}', text)
        word_count = defaultdict(int)
        
        for word in words:
            if word not in stop_words and len(word) >= 2:
                word_count[word] += 1
                
        # 返回高频词
        sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)
        return [word for word, count in sorted_words]
        
    def _simple_sentiment_analysis(self, messages: List[Dict]) -> Dict:
        """简单情绪分析"""
        positive_words = ['好', '棒', '优秀', '开心', '哈哈', '谢谢', '爱你', '赞', '不错', '完美', '顺利']
        negative_words = ['差', '糟', '难过', '生气', '讨厌', '失败', '问题', '麻烦', '累', '郁闷', '烦']
        
        positive_count = 0
        negative_count = 0
        
        for msg in messages:
            content = msg['content']
            for word in positive_words:
                if word in content:
                    positive_count += 1
            for word in negative_words:
                if word in content:
                    negative_count += 1
                    
        total = positive_count + negative_count
        if total == 0:
            return {"mood": "中性", "positive_ratio": 0.5}
            
        positive_ratio = positive_count / total
        
        if positive_ratio > 0.6:
            mood = "积极"
        elif positive_ratio < 0.4:
            mood = "消极"
        else:
            mood = "中性"
            
        return {
            "mood": mood,
            "positive_ratio": round(positive_ratio, 2),
            "positive_count": positive_count,
            "negative_count": negative_count
        }
        
    def _extract_action_items(self, messages: List[Dict]) -> List[str]:
        """提取可能的待办事项"""
        action_keywords = ['需要', '记得', '别忘了', '待办', 'TODO', '明天', '下周', '待处理']
        action_items = []
        
        for msg in messages:
            content = msg['content']
            for keyword in action_keywords:
                if keyword in content and len(content) < 100:
                    action_items.append(f"[{msg['sender']}] {content}")
                    break
                    
        return action_items[:5]  # 最多返回5条
        
    def _save_analysis(self, analysis: Dict):
        """保存AI分析结果"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO ai_analysis (chat_name, summary, sentiment, key_topics, action_items)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            analysis['chat_name'],
            analysis['summary'],
            json.dumps(analysis['sentiment']),
            json.dumps(analysis['key_topics']),
            json.dumps(analysis['action_items'])
        ))
        
        conn.commit()
        conn.close()
        
    def export_report(self, chat_name: str, output_file: str = None):
        """导出分析报告"""
        if output_file is None:
            output_file = f"wechat_report_{chat_name}_{datetime.now().strftime('%Y%m%d')}.txt"
            
        summary = self.generate_summary(chat_name)
        analysis = self.ai_analyze(chat_name)
        
        report = []
        report.append("=" * 60)
        report.append("📊 微信聊天记录AI分析报告")
        report.append("=" * 60)
        report.append(f"\n聊天对象: {chat_name}")
        report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("\n" + "-" * 60)
        
        report.append("\n📈 基础统计")
        report.append(f"  总消息数: {summary.get('total_messages', 0)}")
        report.append(f"  参与人数: {summary.get('unique_senders', 0)}")
        report.append(f"  最活跃日期: {summary.get('most_active_day', 'N/A')} ({summary.get('most_active_count', 0)}条)")
        report.append(f"  日均消息: {summary.get('average_daily', 0)}")
        
        report.append("\n👥 发送者分布")
        for sender, count in summary.get('sender_distribution', {}).items():
            report.append(f"  {sender}: {count}条")
            
        report.append("\n🎭 情绪分析")
        sentiment = analysis.get('sentiment', {})
        report.append(f"  整体情绪: {sentiment.get('mood', 'N/A')}")
        report.append(f"  积极度: {sentiment.get('positive_ratio', 0) * 100:.1f}%")
        
        report.append("\n🔑 关键话题")
        for topic in analysis.get('key_topics', [])[:10]:
            report.append(f"  • {topic}")
            
        report.append("\n✅ 可能的待办事项")
        for item in analysis.get('action_items', []):
            report.append(f"  • {item}")
            
        report.append("\n" + "=" * 60)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))
            
        print(f"\n💾 报告已保存: {output_file}")
        return output_file


def main():
    """主程序"""
    print("=" * 60)
    print("💬 微信对话AI记录器")
    print("智能分析微信聊天记录")
    print("=" * 60)
    
    recorder = WeChatRecorder()
    
    while True:
        print("\n📋 功能菜单:")
        print("1. 导入聊天记录(文本文件)")
        print("2. 导入聊天记录(JSON文件)")
        print("3. 查看聊天列表")
        print("4. 生成聊天摘要")
        print("5. AI智能分析")
        print("6. 导出分析报告")
        print("0. 退出")
        
        choice = input("\n请选择: ").strip()
        
        if choice == '1':
            file_path = input("请输入文本文件路径: ").strip()
            chat_name = input("请输入聊天名称(留空使用文件名): ").strip() or None
            recorder.import_from_txt(file_path, chat_name)
            
        elif choice == '2':
            file_path = input("请输入JSON文件路径: ").strip()
            recorder.import_from_json(file_path)
            
        elif choice == '3':
            chats = recorder.get_chat_list()
            print("\n💬 聊天列表:")
            for chat in chats:
                print(f"  • {chat['name']} ({chat['message_count']}条消息)")
                
        elif choice == '4':
            chat_name = input("请输入聊天名称: ").strip()
            summary = recorder.generate_summary(chat_name)
            print(f"\n📊 聊天摘要:")
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            
        elif choice == '5':
            chat_name = input("请输入聊天名称: ").strip()
            analysis = recorder.ai_analyze(chat_name)
            print(f"\n🤖 AI分析结果:")
            print(json.dumps(analysis, ensure_ascii=False, indent=2))
            
        elif choice == '6':
            chat_name = input("请输入聊天名称: ").strip()
            recorder.export_report(chat_name)
            
        elif choice == '0':
            print("👋 再见!")
            break
            
        else:
            print("⚠️ 无效选项")


if __name__ == "__main__":
    main()
