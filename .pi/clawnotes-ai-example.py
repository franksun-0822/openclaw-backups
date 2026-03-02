#!/usr/bin/env python3
"""
ClawNotes AI 集成示例
展示如何将备忘录与 AI 工作流集成
"""

from datetime import datetime
from clawnotes import ClawNotes

class AIAssistantNotes:
    """AI 助手备忘录集成"""
    
    def __init__(self):
        self.notes = ClawNotes()
    
    def log_ai_conversation(self, topic: str, key_points: list, action_items: list = None):
        """
        记录 AI 对话摘要到备忘录
        
        Args:
            topic: 对话主题
            key_points: 关键要点列表
            action_items: 待办事项列表
        """
        title = f"🤖 AI对话 {topic} {datetime.now().strftime('%m-%d %H:%M')}"
        
        body = f"""主题: {topic}
时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

💡 关键要点:
"""
        for i, point in enumerate(key_points, 1):
            body += f"{i}. {point}\n"
        
        if action_items:
            body += "\n✅ 待办事项:\n"
            for item in action_items:
                body += f"☐ {item}\n"
        
        return self.notes.create_note(title, body, folder="AI对话记录")
    
    def save_insight(self, insight: str, category: str = "一般"):
        """保存重要洞察"""
        title = f"💡 洞察 {category} {datetime.now().strftime('%m-%d')}"
        
        # 检查是否已存在今天的洞察笔记
        existing = self.notes.search_notes(f"洞察 {category}")
        
        if existing and any(category in n['title'] for n in existing):
            # 追加到现有笔记
            for note in existing:
                if category in note['title'] and datetime.now().strftime('%m-%d') in note['title']:
                    self.notes.append_note(note['title'], f"\n[{datetime.now().strftime('%H:%M')}] {insight}")
                    return "✅ 洞察已追加"
        
        # 创建新笔记
        return self.notes.create_note(title, f"[{datetime.now().strftime('%H:%M')}] {insight}", folder="AI洞察")
    
    def create_project_plan(self, project_name: str, objectives: list, tasks: list):
        """创建项目规划备忘录"""
        title = f"📋 项目规划 {project_name}"
        
        body = f"""项目: {project_name}
创建时间: {datetime.now().strftime('%Y-%m-%d')}

🎯 项目目标:
"""
        for obj in objectives:
            body += f"- {obj}\n"
        
        body += "\n📌 任务清单:\n"
        for i, task in enumerate(tasks, 1):
            body += f"{i}. ☐ {task}\n"
        
        body += f"""
📝 进度记录:
[{datetime.now().strftime('%m-%d')}] 项目启动

"""
        return self.notes.create_note(title, body, folder="项目规划")
    
    def log_daily_summary(self, completed: list, planned: list, insights: str = None):
        """记录每日总结"""
        title = f"📅 每日总结 {datetime.now().strftime('%Y-%m-%d')}"
        
        body = f"""日期: {datetime.now().strftime('%Y年%m月%d日')}

✅ 今日完成:
"""
        for item in completed:
            body += f"- {item}\n"
        
        body += "\n📋 明日计划:\n"
        for item in planned:
            body += f"- {item}\n"
        
        if insights:
            body += f"\n💭 思考与洞察:\n{insights}\n"
        
        return self.notes.create_note(title, body, folder="每日总结")
    
    def track_learning(self, subject: str, content: str, resources: list = None):
        """记录学习笔记"""
        title = f"📚 学习 {subject} {datetime.now().strftime('%m-%d')}"
        
        body = f"""学习主题: {subject}
时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}

📝 学习内容:
{content}

"""
        if resources:
            body += "🔗 参考资料:\n"
            for res in resources:
                body += f"- {res}\n"
        
        return self.notes.create_note(title, body, folder="学习笔记")


# 使用示例
if __name__ == '__main__':
    ai_notes = AIAssistantNotes()
    
    # 示例 1: 记录 AI 对话
    ai_notes.log_ai_conversation(
        topic="API 设计讨论",
        key_points=[
            "RESTful API 比 GraphQL 更适合当前项目",
            "需要考虑限流和缓存策略",
            "OAuth2 认证是必要功能"
        ],
        action_items=[
            "设计 API 接口文档",
            "实现限流中间件",
            "集成 OAuth2 认证"
        ]
    )
    
    # 示例 2: 保存洞察
    ai_notes.save_insight(
        insight="自动化是提升效率的关键，应该优先实现高频重复任务",
        category="效率"
    )
    
    # 示例 3: 创建项目规划
    ai_notes.create_project_plan(
        project_name="智能备忘录系统",
        objectives=[
            "实现备忘录自动化管理",
            "集成 AI 内容分析",
            "支持多平台同步"
        ],
        tasks=[
            "搭建基础框架",
            "实现 AppleScript 接口",
            "开发 AI 集成功能",
            "测试和优化"
        ]
    )
    
    print("✅ AI 备忘录集成示例已执行")
