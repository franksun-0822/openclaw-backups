#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox to Obsidian 智能同步脚本
- 增量同步（不重复）
- 智能分类（25个主题）
- 无无法归类的文章（强制匹配）
"""

import sqlite3
import json
import os
import hashlib
import re
from datetime import datetime
from pathlib import Path

# 配置路径
CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
OBSIDIAN_VAULT = os.path.expanduser("~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库")
SYNC_LOG = os.path.join(OBSIDIAN_VAULT, ".sync_log.json")
TARGET_DIR = os.path.join(OBSIDIAN_VAULT, "Cubox 导入", "🤖 智能分类")

# 智能分类规则 - 25个主题
CLASSIFICATION_RULES = {
    "⚡ OpenClaw": {
        "keywords": ["openclaw", "claw", "agent", "skill", "n8n", "automation", "工作流", "自动化"],
        "weight": 10
    },
    "🤖 AI 与大模型": {
        "keywords": ["ai", "llm", "gpt", "claude", "deepseek", "ollama", "大模型", "人工智能", "机器学习", "神经网络", "llama", "chatgpt", "anythingllm", "cherry studio"],
        "weight": 10
    },
    "🤖 扣子 Coze": {
        "keywords": ["coze", "扣子", "字节", "bot", "插件", "工作流"],
        "weight": 10
    },
    "🌐 系统思维": {
        "keywords": ["系统", "system", "整体", "关系", "反馈", "回路", "动态", "复杂性"],
        "weight": 10
    },
    "🎯 逻辑思维": {
        "keywords": ["逻辑", "logic", "推理", "论证", "批判性", "思维", "思考"],
        "weight": 10
    },
    "⚙️ 流程管理": {
        "keywords": ["流程", "process", "sop", "标准", "规范", "优化", "效率", "管理", "运营"],
        "weight": 10
    },
    "💼 职场与管理": {
        "keywords": ["职场", "管理", "manager", "leadership", "团队", "沟通", "汇报", "绩效", "升职", " career"],
        "weight": 10
    },
    "🏢 组织与 HR": {
        "keywords": ["组织", "hr", "人力", "招聘", "绩效", "考核", "团队建设", "企业文化"],
        "weight": 10
    },
    "📕 毛选与战略": {
        "keywords": ["毛选", "毛泽东", "战略", "战术", "持久战", "矛盾", "实践", "认识"],
        "weight": 10
    },
    "📗 孙子兵法": {
        "keywords": ["孙子兵法", "孙子", "兵法的", "谋略", "计策", "战争"],
        "weight": 10
    },
    "📜 资治通鉴与历史": {
        "keywords": ["资治通鉴", "历史", "史记", "古代", "朝代", "帝王", "政治"],
        "weight": 10
    },
    "🎭 谋略与权术": {
        "keywords": ["谋略", "权术", "厚黑", "人性", "鬼谷子", "心机", "城府"],
        "weight": 10
    },
    "💬 人性与沟通": {
        "keywords": ["人性", "沟通", "情商", "心理学", "人际", "关系", "社交", "表达"],
        "weight": 10
    },
    "🧠 认知与心理": {
        "keywords": ["认知", "心理", "大脑", "思维", "习惯", "注意力", "学习", "记忆"],
        "weight": 10
    },
    "🔍 底层逻辑": {
        "keywords": ["底层", "本质", "原理", "逻辑", "第一性", "模型", "思维模型"],
        "weight": 10
    },
    "📖 学习与阅读": {
        "keywords": ["学习", "阅读", "读书", "知识", "方法", "笔记", "效率", "记忆"],
        "weight": 9
    },
    "📝 Obsidian 与笔记": {
        "keywords": ["obsidian", "笔记", "notion", "logseq", "知识管理", "第二大脑", "zettelkasten"],
        "weight": 10
    },
    "💻 编程开发": {
        "keywords": ["编程", "代码", "开发", "python", "javascript", "算法", "架构", "设计模式"],
        "weight": 10
    },
    "🖥️ NAS 与工具": {
        "keywords": ["nas", "群晖", "工具", "软件", "app", "效率", "mac", "docker"],
        "weight": 9
    },
    "📦 供应链": {
        "keywords": ["供应链", "采购", "物流", "仓储", "供应商", "库存", "成本"],
        "weight": 10
    },
    "📊 汇报与演示": {
        "keywords": ["汇报", "ppt", "演示", "演讲", "表达", "展示", "数据可视化"],
        "weight": 9
    },
    "📱 产品与运营": {
        "keywords": ["产品", "运营", "pm", "prd", "需求", "用户", "增长", "数据分析"],
        "weight": 9
    },
    "🚀 创业与商业": {
        "keywords": ["创业", "商业", "商业模式", "投资", "融资", " Startup", "商机"],
        "weight": 9
    },
    "📚 书籍推荐": {
        "keywords": ["书籍", "书单", "推荐", "必读", "好书", "经典"],
        "weight": 8
    },
    "💰 财富与理财": {
        "keywords": ["财富", "理财", "投资", "基金", "股票", "财务自由", "赚钱", "副业"],
        "weight": 9
    }
}

def load_sync_log():
    """加载同步日志，获取已同步的URL列表"""
    if os.path.exists(SYNC_LOG):
        with open(SYNC_LOG, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"synced_urls": []}

def save_sync_log(log_data):
    """保存同步日志"""
    with open(SYNC_LOG, 'w', encoding='utf-8') as f:
        json.dump(log_data, f, ensure_ascii=False, indent=2)

def get_url_hash(url):
    """计算URL的MD5哈希"""
    return hashlib.md5(url.encode('utf-8')).hexdigest()

def classify_article(title, description, content=""):
    """
    智能分类文章
    返回最匹配的主题
    """
    text = f"{title} {description} {content}".lower()
    scores = {}
    
    for category, rules in CLASSIFICATION_RULES.items():
        score = 0
        for keyword in rules["keywords"]:
            if keyword.lower() in text:
                score += rules["weight"]
                # 标题匹配权重更高
                if keyword.lower() in title.lower():
                    score += rules["weight"] * 2
        if score > 0:
            scores[category] = score
    
    if scores:
        # 返回得分最高的分类
        return max(scores, key=scores.get)
    else:
        # 强制匹配到"学习与阅读"作为兜底
        return "📖 学习与阅读"

def sanitize_filename(filename):
    """清理文件名，移除非法字符"""
    # 移除或替换Windows和Mac的非法字符
    filename = re.sub(r'[\\/*?:"<>|]', "_", filename)
    # 移除emoji（保留中文）
    filename = re.sub(r'[^\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\w\s\-\.]', "", filename)
    # 限制长度
    if len(filename) > 100:
        filename = filename[:100]
    return filename.strip()

def create_markdown_file(title, url, description, category, word_count, created_date):
    """创建Markdown文件"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    md_content = f"""---
title: "{title}"
date: "{created_date}"
category: "{category}"
tags: []
source: "{url}"
imported: "{now}"
---

# {title}

> **来源**: [{url}]({url})  
> **导入时间**: {now}  
> **分类**: {category}

---

## 摘要

{description}

---

## 正文

无正文内容

---

## 我的笔记

> 在此处添加你的思考和笔记

---

*本文自动从 Cubox 导入*
"""
    return md_content

def sync_cubox_to_obsidian():
    """主同步函数"""
    print("🚀 开始 Cubox 到 Obsidian 同步...")
    
    # 加载同步日志
    sync_log = load_sync_log()
    synced_urls = set(sync_log.get("synced_urls", []))
    
    # 连接 Cubox 数据库
    try:
        conn = sqlite3.connect(CUBOX_DB)
        cursor = conn.cursor()
        
        # 查询未归档的最新文章
        cursor.execute("""
            SELECT ZTITLE, ZURL, ZDESC, ZARTICLEWORDCOUNT, 
                   datetime(ZCREATEDATE + 978307200, 'unixepoch', 'localtime') as created_date
            FROM ZBOOKMARK 
            WHERE ZARCHIVING = 0 
            ORDER BY ZCREATEDATE DESC
        """)
        
        articles = cursor.fetchall()
        conn.close()
        
    except Exception as e:
        print(f"❌ 连接 Cubox 数据库失败: {e}")
        return
    
    # 统计
    new_articles = []
    skipped = 0
    
    for article in articles:
        title, url, description, word_count, created_date = article
        
        # 检查是否已同步
        if url in synced_urls:
            skipped += 1
            continue
        
        # 智能分类
        category = classify_article(title, description)
        
        # 准备文件路径
        category_dir = os.path.join(TARGET_DIR, category)
        os.makedirs(category_dir, exist_ok=True)
        
        # 创建文件名
        safe_title = sanitize_filename(title)
        if not safe_title:
            safe_title = f"article_{get_url_hash(url)[:8]}"
        filename = f"{safe_title}.md"
        filepath = os.path.join(category_dir, filename)
        
        # 处理重名文件
        counter = 1
        while os.path.exists(filepath):
            filename = f"{safe_title}_{counter}.md"
            filepath = os.path.join(category_dir, filename)
            counter += 1
        
        # 创建 Markdown 内容
        md_content = create_markdown_file(
            title, url, description, category, word_count, created_date
        )
        
        # 写入文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        # 记录已同步
        synced_urls.add(url)
        new_articles.append({
            "title": title,
            "category": category,
            "file": filename
        })
        
        print(f"✅ 已同步: [{category}] {title[:50]}...")
    
    # 保存同步日志
    sync_log["synced_urls"] = list(synced_urls)
    save_sync_log(sync_log)
    
    # 生成报告
    print(f"\n📊 同步完成!")
    print(f"   - 新同步文章: {len(new_articles)} 篇")
    print(f"   - 已存在跳过: {skipped} 篇")
    
    if new_articles:
        # 按分类统计
        category_count = {}
        for article in new_articles:
            cat = article["category"]
            category_count[cat] = category_count.get(cat, 0) + 1
        
        print(f"\n📁 分类分布:")
        for cat, count in sorted(category_count.items(), key=lambda x: -x[1]):
            print(f"   - {cat}: {count} 篇")

if __name__ == "__main__":
    sync_cubox_to_obsidian()
