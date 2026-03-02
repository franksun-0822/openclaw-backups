#!/usr/bin/env python3
"""
Conversation Memory System - 对话历史记忆系统
自动记录、分类和检索对话历史
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict

@dataclass
class ConversationTurn:
    """单次对话回合"""
    timestamp: str
    user_message: str
    assistant_response: str
    category: str = "general"  # 分类：general, technical, permission, config, query
    tools_used: List[str] = None
    important: bool = False  # 是否重要（需要长期记忆）
    
    def __post_init__(self):
        if self.tools_used is None:
            self.tools_used = []

@dataclass
class ConversationSession:
    """对话会话"""
    session_id: str
    start_time: str
    end_time: Optional[str] = None
    turns: List[ConversationTurn] = None
    summary: str = ""
    topics: List[str] = None
    
    def __post_init__(self):
        if self.turns is None:
            self.turns = []
        if self.topics is None:
            self.topics = []

class ConversationMemory:
    """对话记忆管理器"""
    
    def __init__(self, memory_dir: str = None):
        if memory_dir is None:
            memory_dir = Path.home() / ".openclaw" / "memory"
        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_session: Optional[ConversationSession] = None
        self.sessions_file = self.memory_dir / "sessions.json"
        self.load_sessions()
    
    def load_sessions(self) -> List[ConversationSession]:
        """加载所有会话"""
        if self.sessions_file.exists():
            with open(self.sessions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.sessions = [ConversationSession(**s) for s in data]
        else:
            self.sessions = []
        return self.sessions
    
    def save_sessions(self):
        """保存所有会话"""
        data = [asdict(s) for s in self.sessions]
        with open(self.sessions_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def start_session(self) -> ConversationSession:
        """开始新会话"""
        session_id = hashlib.md5(
            datetime.now().isoformat().encode()
        ).hexdigest()[:8]
        
        self.current_session = ConversationSession(
            session_id=session_id,
            start_time=datetime.now().isoformat()
        )
        return self.current_session
    
    def end_session(self, summary: str = "", topics: List[str] = None):
        """结束当前会话"""
        if self.current_session:
            self.current_session.end_time = datetime.now().isoformat()
            self.current_session.summary = summary
            if topics:
                self.current_session.topics = topics
            
            self.sessions.append(self.current_session)
            self.save_sessions()
            
            session = self.current_session
            self.current_session = None
            return session
    
    def add_turn(self, user_msg: str, assistant_resp: str, 
                 category: str = "general", tools: List[str] = None,
                 important: bool = False):
        """添加对话回合"""
        if not self.current_session:
            self.start_session()
        
        turn = ConversationTurn(
            timestamp=datetime.now().isoformat(),
            user_message=user_msg,
            assistant_response=assistant_resp[:500] + "..." if len(assistant_resp) > 500 else assistant_resp,
            category=category,
            tools_used=tools or [],
            important=important
        )
        
        self.current_session.turns.append(turn)
        self.save_sessions()
    
    def search_memory(self, keyword: str, limit: int = 10) -> List[Dict]:
        """搜索历史记忆"""
        results = []
        
        for session in reversed(self.sessions):
            for turn in reversed(session.turns):
                user_msg = turn.get('user_message', '') if isinstance(turn, dict) else turn.user_message
                assistant_resp = turn.get('assistant_response', '') if isinstance(turn, dict) else turn.assistant_response
                category = turn.get('category', 'general') if isinstance(turn, dict) else turn.category
                timestamp = turn.get('timestamp', '') if isinstance(turn, dict) else turn.timestamp
                
                if keyword.lower() in user_msg.lower() or keyword.lower() in assistant_resp.lower():
                    results.append({
                        'session_id': session.session_id,
                        'timestamp': timestamp,
                        'user': user_msg,
                        'assistant': assistant_resp,
                        'category': category
                    })
                    if len(results) >= limit:
                        return results
        
        return results
    
    def get_category_stats(self) -> Dict[str, int]:
        """获取对话分类统计"""
        stats = defaultdict(int)
        
        for session in self.sessions:
            for turn in session.turns:
                stats[turn.category] += 1
        
        return dict(stats)
    
    def get_important_memories(self) -> List[Dict]:
        """获取重要记忆"""
        memories = []
        
        for session in self.sessions:
            for turn in session.turns:
                if turn.important:
                    memories.append({
                        'session_id': session.session_id,
                        'timestamp': turn.timestamp,
                        'user': turn.user_message,
                        'category': turn.category
                    })
        
        return memories
    
    def generate_summary(self, session_id: str = None) -> str:
        """生成会话摘要"""
        if session_id:
            session = next((s for s in self.sessions if s.session_id == session_id), None)
        else:
            session = self.current_session or (self.sessions[-1] if self.sessions else None)
        
        if not session:
            return "没有可用的会话记录"
        
        summary = f"""
会话摘要
========
会话ID: {session.session_id}
开始时间: {session.start_time}
结束时间: {session.end_time or '进行中'}
对话轮数: {len(session.turns)}
涉及主题: {', '.join(session.topics) if session.topics else '未分类'}

对话分类统计:
"""
        
        category_count = defaultdict(int)
        for turn in session.turns:
            cat = turn.get('category', 'general') if isinstance(turn, dict) else turn.category
            category_count[cat] += 1
        
        for cat, count in sorted(category_count.items(), key=lambda x: x[1], reverse=True):
            summary += f"  - {cat}: {count} 轮\n"
        
        summary += "\n重要对话:\n"
        important_count = 0
        for turn in session.turns:
            is_important = turn.get('important', False) if isinstance(turn, dict) else turn.important
            user_msg = turn.get('user_message', '') if isinstance(turn, dict) else turn.user_message
            if is_important:
                summary += f"  [{turn.get('category', 'general') if isinstance(turn, dict) else turn.category}] {user_msg[:50]}...\n"
                important_count += 1
        
        if important_count == 0:
            summary += "  (无重要标记)\n"
        
        return summary
    
    def export_conversation(self, session_id: str = None, format: str = "markdown") -> str:
        """导出对话记录"""
        if session_id:
            session = next((s for s in self.sessions if s.session_id == session_id), None)
        else:
            session = self.current_session or (self.sessions[-1] if self.sessions else None)
        
        if not session:
            return "没有可用的会话记录"
        
        if format == "markdown":
            output = f"# 对话记录 - {session.session_id}\n\n"
            output += f"**开始时间**: {session.start_time}\n"
            output += f"**结束时间**: {session.end_time or '进行中'}\n\n"
            
            for i, turn in enumerate(session.turns, 1):
                output += f"## 第 {i} 轮 ({turn.category})\n\n"
                output += f"**用户**: {turn.user_message}\n\n"
                output += f"**助手**: {turn.assistant_response}\n\n"
                output += "---\n\n"
        else:
            output = json.dumps(asdict(session), ensure_ascii=False, indent=2)
        
        return output


# 单例实例
_memory_instance = None

def get_memory() -> ConversationMemory:
    """获取记忆管理器实例"""
    global _memory_instance
    if _memory_instance is None:
        _memory_instance = ConversationMemory()
    return _memory_instance


if __name__ == '__main__':
    import sys
    
    memory = get_memory()
    
    if len(sys.argv) < 2:
        print("用法: python conversation_memory.py [命令]")
        print("")
        print("命令:")
        print("  summary [session_id]  - 生成会话摘要")
        print("  search [关键词]       - 搜索历史记忆")
        print("  stats                 - 显示统计信息")
        print("  export [session_id]   - 导出会话记录")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "summary":
        session_id = sys.argv[2] if len(sys.argv) > 2 else None
        print(memory.generate_summary(session_id))
    
    elif command == "search":
        if len(sys.argv) < 3:
            print("请提供搜索关键词")
            sys.exit(1)
        keyword = sys.argv[2]
        results = memory.search_memory(keyword)
        print(f"找到 {len(results)} 条记录:")
        for r in results:
            print(f"  [{r['category']}] {r['user'][:50]}...")
    
    elif command == "stats":
        stats = memory.get_category_stats()
        print("对话分类统计:")
        for cat, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
            print(f"  {cat}: {count}")
    
    elif command == "export":
        session_id = sys.argv[2] if len(sys.argv) > 2 else None
        print(memory.export_conversation(session_id))
    
    else:
        print(f"未知命令: {command}")
