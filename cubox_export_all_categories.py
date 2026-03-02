#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 全部分类 → 飞书知识库内容生成器
生成所有45个分类的内容
"""

import sqlite3
import os
import sys
sys.path.insert(0, os.path.expanduser('~/.openclaw/workspace'))

from datetime import datetime
import cubox_ai_processor as processor

# 所有45个分类按主题分组
CATEGORY_GROUPS = {
    'AI技术': ['⚡ OpenClaw', '🤖 AI与大模型', '💻 编程开发', '🤖 扣子Coze', 
               '📝 Obsidian与笔记', '🖥️ NAS与工具', '📱 科技与数码'],
    
    '思维认知': ['📗 孙子兵法', '📕 毛选与战略', '🎭 谋略与权术', '🌐 系统思维', 
                 '🎯 逻辑思维', '🔍 底层逻辑', '🧠 认知与心理', '💬 人性与沟通',
                 '🧘 心理与情绪', '🤝 社交与人脉'],
    
    '职场管理': ['💼 职场与管理', '⚙️ 流程管理', '🏢 组织与HR', '📊 汇报与演示', 
                 '📦 供应链', '📱 产品与运营'],
    
    '商业创业': ['🚀 创业与商业', '💰 投资理财'],
    
    '学习成长': ['📖 学习与阅读', '📚 书籍推荐', '🌍 英语与外语', '✍️ 写作与表达'],
    
    '生活兴趣': ['💪 健康与运动', '🏠 房产与家居', '👨‍👩‍👧‍👦 家庭与育儿', '🍳 美食与烹饪', 
                 '✈️ 旅游与地理', '🚗 汽车与出行', '🎬 影视与娱乐', '🎨 音乐与艺术'],
    
    '人文历史': ['📜 资治通鉴与历史', '📜 历史与文化', '🤔 哲学与宗教'],
    
    '专业领域': ['⚖️ 法律与政策', '🔬 科学与科普', '📰 时事与新闻'],
}

def generate_structure_template(title, url, desc, category):
    """生成结构化笔记模板"""
    return f"""### {title}

**原文链接**: [{url}]({url})

**核心概念**: 
（待AI提取：一句话定义）

**关键要点**:
1. （要点1）
2. （要点2）
3. （要点3）

**系统思考**:
- 输入: （问题/现象）
- 过程: （机制/原理）
- 输出: （结果/影响）
- 反馈: （验证/迭代）

**行动项**:
- [ ] （待填写）

**原文摘要**: {desc[:100] if desc else '暂无'}...

---

"""

def main():
    # 获取所有文章
    CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE FROM ZBOOKMARK ORDER BY ZCREATEDATE DESC")
    articles = cursor.fetchall()
    conn.close()
    
    print(f"📚 Cubox总文章数: {len(articles)}")
    print("="*60)
    
    # 按分类组织
    categorized = {cat: [] for group in CATEGORY_GROUPS.values() for cat in group}
    
    for title, url, desc, createdate in articles:
        if not title:
            continue
        category = processor.classify_article(title, desc or "")
        if category and category != '🤖 待AI分类' and category in categorized:
            categorized[category].append({
                'title': title, 'url': url, 'desc': desc or ''
            })
    
    # 为每个大组生成一个文件
    export_dir = os.path.expanduser("~/.openclaw/workspace/feishu_export_all")
    os.makedirs(export_dir, exist_ok=True)
    
    total_generated = 0
    
    for group_name, categories in CATEGORY_GROUPS.items():
        # 计算该组总文章数
        group_articles = []
        for cat in categories:
            group_articles.extend([(cat, a) for a in categorized.get(cat, [])])
        
        if not group_articles:
            continue
            
        # 生成文件
        filename = f"{group_name}知识库.md"
        filepath = os.path.join(export_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# {group_name} 知识库\n\n")
            f.write(f"> 共 {len(group_articles)} 篇文章\n")
            f.write(f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
            f.write(f"> 包含分类: {', '.join(categories)}\n\n")
            f.write("---\n\n")
            
            # 按分类组织内容
            for cat in categories:
                cat_articles = categorized.get(cat, [])
                if not cat_articles:
                    continue
                    
                f.write(f"## {cat} ({len(cat_articles)}篇)\n\n")
                
                # 只生成前30篇的完整结构化模板
                for i, article in enumerate(cat_articles[:30], 1):
                    template = generate_structure_template(
                        article['title'], article['url'], article['desc'], cat
                    )
                    f.write(template)
                
                # 剩余文章只列标题
                if len(cat_articles) > 30:
                    f.write(f"**还有 {len(cat_articles) - 30} 篇文章，目录如下：**\n\n")
                    for i, article in enumerate(cat_articles[30:], 31):
                        f.write(f"{i}. [{article['title']}]({article['url']})\n")
                    f.write("\n")
                
                f.write("---\n\n")
        
        total_generated += len(group_articles)
        print(f"✅ {group_name}: {len(group_articles)}篇 → {filename}")
    
    print("="*60)
    print(f"✅ 完成！共生成 {total_generated} 篇文章的内容")
    print(f"📂 文件位置: {export_dir}")
    
    return total_generated

if __name__ == "__main__":
    main()
