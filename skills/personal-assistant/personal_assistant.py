#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
招财个人助理 - 完整版
集成：知识查询、日报推送、快速笔记、待办提醒、智能问答
"""

import sqlite3
import os
import json
import re
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Tuple

# ============ 配置 ============
CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
OBSIDIAN_VAULT = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
CONFIG_FILE = os.path.expanduser("~/.openclaw/workspace/personal-assistant-config.json")

# 确保配置目录存在
os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)

class PersonalAssistant:
    """招财个人助理核心类"""
    
    def __init__(self):
        self.config = self._load_config()
        self.user_id = self.config.get("user_id", "default_user")
    
    def _load_config(self) -> dict:
        """加载配置"""
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "user_id": "your_feishu_user_id",
            "daily_push_time": "09:00",
            "enabled_features": ["search", "note", "reminder", "summary", "qa"]
        }
    
    def _save_config(self):
        """保存配置"""
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    
    # ============ 核心处理入口 ============
    
    def process(self, message: str, user_id: str = None) -> str:
        """
        处理用户消息，智能识别意图
        
        支持命令:
        - 搜 {关键词} - 知识查询
        - 记 {内容} - 快速笔记
        - 提醒 {事项} {时间} - 定时提醒
        - 总结/日报 - 日报推送
        - 帮助 - 显示帮助信息
        - 其他 - 智能问答
        """
        if user_id and user_id != self.config.get("user_id"):
            return "🐾 抱歉，我只为主人服务。如需使用，请配置你的用户ID。"
        
        message = message.strip()
        
        # 命令识别
        if message.startswith("搜 "):
            return self.search_knowledge(message[2:].strip())
        
        elif message.startswith("记 "):
            return self.save_note(message[2:].strip())
        
        elif message.startswith("提醒 "):
            return self.set_reminder(message[3:].strip())
        
        elif message in ["总结", "日报", "今日收藏"]:
            return self.daily_summary()
        
        elif message in ["帮助", "help", "?", "？"]:
            return self.show_help()
        
        elif message.startswith("设置 "):
            return self.handle_settings(message[3:].strip())
        
        else:
            # 智能问答模式
            return self.smart_qa(message)
    
    # ============ 功能1: 知识查询 ============
    
    def search_knowledge(self, keyword: str, limit: int = 5) -> str:
        """
        在 Cubox 知识库中搜索
        
        Args:
            keyword: 搜索关键词
            limit: 返回结果数量
        """
        if not os.path.exists(CUBOX_DB):
            return "❌ Cubox 数据库未找到，请确认 Cubox 已安装并登录。"
        
        try:
            conn = sqlite3.connect(CUBOX_DB)
            cursor = conn.cursor()
            
            # 多字段搜索
            cursor.execute("""
                SELECT ZTITLE, ZDESC, ZURL, ZCREATEDATE, ZARTICLEWORDCOUNT
                FROM ZBOOKMARK 
                WHERE ZTITLE LIKE ? OR ZDESC LIKE ? OR ZCONTENT LIKE ?
                ORDER BY ZCREATEDATE DESC 
                LIMIT ?
            """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", limit))
            
            results = cursor.fetchall()
            conn.close()
            
            if not results:
                return f"📭 没找到关于「{keyword}」的文章。\n\n建议：\n1. 尝试更简短的关键词\n2. 使用相关词搜索\n3. 先去 Cubox 收藏相关文章"
            
            reply = f"📚 找到 {len(results)} 篇关于「{keyword}」的文章：\n"
            reply += "=" * 40 + "\n\n"
            
            for i, (title, desc, url, createdate, wordcount) in enumerate(results, 1):
                # 转换时间
                if createdate:
                    created = datetime.fromtimestamp(createdate - 978307200).strftime("%m-%d")
                else:
                    created = "未知"
                
                # 分类
                category = self._classify_article(title, desc or "")
                
                # 摘要处理
                desc_short = (desc or "")[:80] + "..." if desc and len(desc) > 80 else (desc or "暂无摘要")
                
                reply += f"**{i}. {title}**\n"
                reply += f"📁 {category} | 📅 {created} | 📝 {wordcount or 0}字\n"
                reply += f"💡 {desc_short}\n"
                reply += f"🔗 {url}\n\n"
            
            return reply
            
        except Exception as e:
            return f"❌ 搜索出错: {str(e)}"
    
    def _classify_article(self, title: str, desc: str) -> str:
        """简单分类文章"""
        text = (title + " " + desc).lower()
        
        categories = [
            (['openclaw', 'open code', 'clawdbot', 'mcp', 'skill', 'ai agent', '智能体', '飞书bot'], '⚡ OpenClaw'),
            (['ai', '大模型', 'llm', 'gpt', 'claude', 'kimi', 'rag'], '🤖 AI'),
            (['供应链', 'srm', '供应商', '采购'], '📦 供应链'),
            (['毛选', '矛盾论', '实践论', '持久战', '战略'], '📕 毛选'),
            (['孙子兵法', '谋略', '布局', '做局'], '📗 兵法'),
            (['思维', '认知', '心理', '逻辑'], '🧠 认知'),
            (['职场', '管理', '领导力', '述职'], '💼 职场'),
            (['流程', 'sop', '优化', 'itil'], '⚙️ 流程'),
        ]
        
        for keywords, category in categories:
            if any(k in text for k in keywords):
                return category
        return "📄 其他"
    
    # ============ 功能2: 快速笔记 ============
    
    def save_note(self, content: str, folder: str = "每日信息") -> str:
        """
        保存笔记到 Obsidian
        
        Args:
            content: 笔记内容
            folder: 保存文件夹，默认"每日信息"
        """
        if not content:
            return "❌ 笔记内容不能为空"
        
        try:
            today = datetime.now()
            date_str = today.strftime("%Y-%m-%d")
            time_str = today.strftime("%H:%M")
            
            # 构建文件路径
            folder_path = os.path.join(OBSIDIAN_VAULT, folder)
            file_path = os.path.join(folder_path, f"{date_str}.md")
            
            # 确保目录存在
            os.makedirs(folder_path, exist_ok=True)
            
            # 构建笔记内容
            note_entry = f"\n- [{time_str}] {content}\n"
            
            # 如果文件不存在，创建文件头
            if not os.path.exists(file_path):
                header = f"---\ntitle: {date_str} 收集箱\ndate: {date_str}\n---\n\n# {date_str} 收集箱\n\n"
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(header)
            
            # 追加内容
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(note_entry)
            
            return f"✅ 已记录到 **{folder}/{date_str}.md**\n\n> {content}\n\n💡 提示：晚上会自动整理到对应主题分类"
            
        except Exception as e:
            return f"❌ 保存笔记失败: {str(e)}"
    
    # ============ 功能3: 定时提醒 ============
    
    def set_reminder(self, content: str) -> str:
        """
        设置定时提醒
        
        格式: 提醒 {事项} {时间}
        时间格式支持:
        - 5分钟后
        - 明天下午3点
        - 2小时后
        - 2026-02-20 15:00
        """
        if not content:
            return "❌ 请提供提醒内容和时间\n\n格式：提醒 {事项} {时间}\n\n示例：\n- 提醒 开会 明天下午3点\n- 提醒 吃药 5分钟后\n- 提醒 交报告 2小时后"
        
        try:
            # 解析时间和内容
            time_str, event = self._parse_reminder_time(content)
            
            if not time_str or not event:
                return "❌ 无法识别时间格式\n\n请使用以下格式：\n- 提醒 开会 明天下午3点\n- 提醒 吃药 5分钟后\n- 提醒 交报告 2026-02-20 15:00"
            
            # 创建 Cron 任务（这里返回配置，实际由调用方处理）
            reminder_config = {
                "type": "reminder",
                "event": event,
                "time": time_str,
                "created_at": datetime.now().isoformat()
            }
            
            # 保存到提醒列表
            reminders = self.config.get("reminders", [])
            reminders.append(reminder_config)
            self.config["reminders"] = reminders
            self._save_config()
            
            return f"⏰ 提醒设置成功！\n\n事项：**{event}**\n时间：**{time_str}**\n\n到时间我会通过飞书通知你。"
            
        except Exception as e:
            return f"❌ 设置提醒失败: {str(e)}"
    
    def _parse_reminder_time(self, content: str) -> Tuple[Optional[str], Optional[str]]:
        """解析提醒时间"""
        # 常见时间模式
        patterns = [
            # X分钟后
            (r'(.+?)\s*(\d+)分钟后?$', lambda m: (datetime.now() + timedelta(minutes=int(m.group(2))).strftime("%Y-%m-%d %H:%M"), m.group(1).strip())),
            # X小时后
            (r'(.+?)\s*(\d+)小时后?$', lambda m: (datetime.now() + timedelta(hours=int(m.group(2))).strftime("%Y-%m-%d %H:%M"), m.group(1).strip())),
            # 明天X点
            (r'(.+?)\s*明天(?:下午)?(\d+)点', lambda m: ((datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d") + f" {int(m.group(2))+12 if '下午' in content else m.group(2)}:00", m.group(1).strip())),
            # 具体日期时间
            (r'(.+?)\s*(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})', lambda m: (m.group(2), m.group(1).strip())),
        ]
        
        for pattern, handler in patterns:
            match = re.search(pattern, content)
            if match:
                return handler(match)
        
        # 默认解析：假设最后一部分是时间描述
        parts = content.rsplit(' ', 1)
        if len(parts) == 2:
            return parts[1], parts[0]
        
        return None, None
    
    # ============ 功能4: 日报推送 ============
    
    def daily_summary(self, days: int = 1) -> str:
        """
        生成日报总结
        
        Args:
            days: 统计天数，默认昨天
        """
        try:
            if not os.path.exists(CUBOX_DB):
                return "❌ Cubox 数据库未找到"
            
            conn = sqlite3.connect(CUBOX_DB)
            cursor = conn.cursor()
            
            # 计算时间范围
            end_date = datetime.now() - timedelta(days=days-1)
            start_date = end_date - timedelta(days=1)
            
            start_ts = start_date.replace(hour=0, minute=0, second=0).timestamp() + 978307200
            end_ts = end_date.replace(hour=0, minute=0, second=0).timestamp() + 978307200
            
            # 查询文章
            cursor.execute("""
                SELECT ZTITLE, ZDESC, ZURL, ZARTICLEWORDCOUNT
                FROM ZBOOKMARK 
                WHERE ZCREATEDATE >= ? AND ZCREATEDATE < ?
                ORDER BY ZCREATEDATE DESC
            """, (start_ts, end_ts))
            
            results = cursor.fetchall()
            conn.close()
            
            if not results:
                return f"📭 {start_date.strftime('%m月%d日')} 没有收藏新文章。\n\n今天记得多学习哦！"
            
            # 分类统计
            categories = {}
            total_words = 0
            for title, desc, url, wordcount in results:
                cat = self._classify_article(title, desc or "")
                categories[cat] = categories.get(cat, 0) + 1
                total_words += wordcount or 0
            
            # 构建报告
            reply = f"📊 **{start_date.strftime('%m月%d日')} 阅读报告**\n"
            reply += "=" * 40 + "\n\n"
            reply += f"📚 共收藏 **{len(results)}** 篇文章\n"
            reply += f"📝 总字数约 **{total_words:,}** 字\n\n"
            
            reply += "**分类分布：**\n"
            for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
                reply += f"  {cat}: {count} 篇\n"
            
            reply += "\n**推荐阅读 TOP 3：**\n"
            for i, (title, desc, url, wordcount) in enumerate(results[:3], 1):
                desc_short = (desc or "")[:60] + "..." if desc and len(desc) > 60 else (desc or "暂无摘要")
                reply += f"{i}. **{title}**\n   {desc_short}\n"
            
            reply += f"\n💡 **提示**：输入「搜 {{关键词}}」可查询历史文章"
            
            return reply
            
        except Exception as e:
            return f"❌ 生成日报失败: {str(e)}"
    
    # ============ 功能5: 智能问答 ============
    
    def smart_qa(self, question: str) -> str:
        """
        基于知识库的智能问答
        
        策略:
        1. 提取关键词
        2. 搜索相关文章
        3. 整合回答
        """
        # 提取关键词（简单实现，可用 NLP 优化）
        keywords = self._extract_keywords(question)
        
        if not keywords:
            return self._default_response()
        
        # 用关键词搜索
        try:
            conn = sqlite3.connect(CUBOX_DB)
            cursor = conn.cursor()
            
            # 构建查询
            conditions = " OR ".join(["ZTITLE LIKE ? OR ZDESC LIKE ?" for _ in keywords])
            params = []
            for kw in keywords:
                params.extend([f"%{kw}%", f"%{kw}%"])
            
            query = f"""
                SELECT ZTITLE, ZDESC, ZURL
                FROM ZBOOKMARK 
                WHERE {conditions}
                ORDER BY ZARTICLEWORDCOUNT DESC
                LIMIT 3
            """
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            conn.close()
            
            if results:
                reply = f"🐾 关于「{question}」，根据你的知识库：\n\n"
                for i, (title, desc, url) in enumerate(results, 1):
                    reply += f"**{i}. {title}**\n"
                    reply += f"   {desc[:100] if desc else '...'}\n"
                    reply += f"   [查看原文]({url})\n\n"
                
                reply += "💡 需要更详细的解答？尝试输入「搜 {关键词}」查看全部相关文章。"
                return reply
            else:
                return f"🐾 关于「{question}」，你的知识库里暂时没有相关内容。\n\n建议：\n1. 先用 Cubox 收藏相关文章\n2. 换个关键词试试\n3. 输入「搜 {question[:5]}」看看有没有类似的文章"
                
        except Exception as e:
            return f"❌ 查询出错: {str(e)}"
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 停用词
        stopwords = {'的', '了', '是', '我', '你', '他', '她', '它', '们', '什么', '怎么', '如何', '为什么', '吗', '呢', '吧', '啊'}
        
        # 简单分词（实际可用 jieba）
        words = re.findall(r'[\u4e00-\u9fa5]{2,}|[a-zA-Z]+', text)
        keywords = [w for w in words if w not in stopwords and len(w) >= 2]
        
        return keywords[:3]  # 取前3个关键词
    
    def _default_response(self) -> str:
        """默认回复"""
        return """🐾 你好！我是你的个人助理 **招财**。

我可以帮你：

📚 **知识查询**
   「搜 系统性思维」- 查询 Cubox 知识库

📝 **快速笔记**
   「记 明天记得给供应商发邮件」- 保存到 Obsidian

⏰ **定时提醒**
   「提醒 开会 明天下午3点」- 到时间通知你

📊 **日报总结**
   「总结」或「日报」- 查看昨日收藏

💬 **智能问答**
   直接提问，我会基于你的知识库回答

输入「帮助」查看完整指南。"""
    
    # ============ 辅助功能 ============
    
    def show_help(self) -> str:
        """显示帮助信息"""
        return """🐾 **招财个人助理 - 完整指南**

━━━━━━━━━━━━━━━━━━━━
📚 **知识查询**
   命令：`搜 {关键词}`
   示例：`搜 OpenClaw`
   功能：在 Cubox 中搜索相关文章

📝 **快速笔记**
   命令：`记 {内容}`
   示例：`记 明天要和供应商谈价格`
   功能：保存到 Obsidian 每日收集箱

⏰ **定时提醒**
   命令：`提醒 {事项} {时间}`
   示例：
     • `提醒 开会 明天下午3点`
     • `提醒 吃药 5分钟后`
     • `提醒 交报告 2小时后`
   功能：到时间通过飞书通知你

📊 **日报总结**
   命令：`总结`、`日报`、`今日收藏`
   功能：查看昨天收藏的文章统计

⚙️ **设置**
   命令：`设置 日报时间 08:00`
   功能：修改默认配置

💬 **智能问答**
   直接输入问题
   示例：`什么是系统性思维？`
   功能：基于知识库智能回答

━━━━━━━━━━━━━━━━━━━━
💡 **小贴士**：
• 每天晚上9点会自动整理 Cubox 文章到 Obsidian
• 每天早上9点推送阅读日报
• 所有笔记会自动分类归档

有问题随时问我！🐾"""
    
    def handle_settings(self, command: str) -> str:
        """处理设置命令"""
        parts = command.split(' ', 1)
        if len(parts) < 2:
            return "❌ 设置格式错误\n\n可用设置：\n- `设置 日报时间 09:00`\n- `设置 用户名 你的名字`"
        
        key, value = parts[0], parts[1]
        
        if key == "日报时间":
            self.config["daily_push_time"] = value
            self._save_config()
            return f"✅ 日报推送时间已设置为 {value}"
        
        elif key == "用户名":
            self.config["user_name"] = value
            self._save_config()
            return f"✅ 用户名已设置为 {value}"
        
        else:
            return f"❌ 未知设置项：{key}\n\n可用设置：日报时间、用户名"


# ============ 入口函数 ============

def main():
    """命令行入口"""
    import sys
    
    assistant = PersonalAssistant()
    
    if len(sys.argv) > 1:
        message = ' '.join(sys.argv[1:])
    else:
        message = input("🐾 招财: 有什么可以帮您的？\n> ")
    
    reply = assistant.process(message)
    print(f"\n{reply}")


if __name__ == "__main__":
    main()
