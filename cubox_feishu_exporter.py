#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox AI结构化处理 + 飞书内容生成器
生成飞书文档格式的结构化笔记
"""

import sqlite3
import os
import json
from datetime import datetime

# 飞书文档映射
FEISHU_DOCS = {
    '⚡ OpenClaw': 'I6IzdosazoxrObxOHvCcl5g7ntd',
    '🤖 AI与大模型': 'I6IzdosazoxrObxOHvCcl5g7ntd',
    '💻 编程开发': 'I6IzdosazoxrObxOHvCcl5g7ntd',
    '🤖 扣子Coze': 'I6IzdosazoxrObxOHvCcl5g7ntd',
    '📝 Obsidian与笔记': 'I6IzdosazoxrObxOHvCcl5g7ntd',
    '🖥️ NAS与工具': 'I6IzdosazoxrObxOHvCcl5g7ntd',
    
    '💼 职场与管理': 'Xg6MdwoMkoZSKBxuOWecil3FnUf',
    '⚙️ 流程管理': 'Xg6MdwoMkoZSKBxuOWecil3FnUf',
    '🏢 组织与HR': 'Xg6MdwoMkoZSKBxuOWecil3FnUf',
    '📊 汇报与演示': 'Xg6MdwoMkoZSKBxuOWecil3FnUf',
    '📦 供应链': 'Xg6MdwoMkoZSKBxuOWecil3FnUf',
    
    '🧠 认知与心理': 'EXgcdkOtmoYNO0x9cYccwkcynBW',
    '💬 人性与沟通': 'EXgcdkOtmoYNO0x9cYccwkcynBW',
    '🧘 心理与情绪': 'EXgcdkOtmoYNO0x9cYccwkcynBW',
    '🤝 社交与人脉': 'EXgcdkOtmoYNO0x9cYccwkcynBW',
    
    '📕 毛选与战略': 'WD0Sd0fpeoX5RUxlyZDc7x3MnJd',
    '🌐 系统思维': 'WD0Sd0fpeoX5RUxlyZDc7x3MnJd',
    '🎯 逻辑思维': 'WD0Sd0fpeoX5RUxlyZDc7x3MnJd',
    '🔍 底层逻辑': 'WD0Sd0fpeoX5RUxlyZDc7x3MnJd',
    
    '🎭 谋略与权术': 'CKjNdZmipoahBzxRVVuc6jc9nVe',
    '📗 孙子兵法': 'CKjNdZmipoahBzxRVVuc6jc9nVe',
    '📜 资治通鉴与历史': 'CKjNdZmipoahBzxRVVuc6jc9nVe',
}

# 分类处理优先级（从高到低）
PRIORITY_CATEGORIES = [
    '⚡ OpenClaw',      # 486篇 - 您的核心关注
    '💼 职场与管理',     # 523篇 - 升职需求
    '🧠 认知与心理',     # 262篇 - 思维提升
    '📕 毛选与战略',     # 231篇 - 战略思维
    '🔍 底层逻辑',       # 185篇 - 认知基础
    '🎭 谋略与权术',     # 142篇 - 职场必备
]

def generate_ai_structure_template(title, url, desc, category):
    """生成AI结构化笔记模板"""
    
    template = f"""# {title}

> 来源: [{url}]({url})  
> 分类: {category}  
> 整理时间: {datetime.now().strftime("%Y-%m-%d")}

---

## 一、核心概念（一句话定义）

（待AI提取：用一句话概括文章核心观点）

---

## 二、关键要点（MECE结构）

### 要点1
- **核心内容**: 
- **适用场景**: 
- **注意事项**: 

### 要点2
- **核心内容**: 
- **适用场景**: 
- **注意事项**: 

### 要点3
- **核心内容**: 
- **适用场景**: 
- **注意事项**: 

---

## 三、系统思考分析

### 输入
（文章讨论的问题/现象）

### 过程
（核心机制/原理）

### 输出
（预期结果/影响）

### 反馈
（如何验证/迭代）

---

## 四、框架模型

（文章提出的任何框架、模型、方法论）

```
框架名称:
├── 要素1
├── 要素2
└── 要素3
```

---

## 五、Actionable Insights

### 立即行动
- [ ] （具体可执行的第一步）

### 本周实践
- [ ] （本周内完成的行动）

### 长期应用
- [ ] （持续使用的习惯/方法）

---

## 六、原文摘要

{desc if desc else '（暂无摘要）'}

---

**关联知识**: （待补充相关笔记链接）  
**个人思考**: （待填写实践心得）  
**标签**: #{category.replace(' ', '')} #Cubox #待整理

---

_结构化模板: MECE + 系统思维 + 框架思维_
"""
    return template

def main():
    """生成飞书知识库内容"""
    conn = sqlite3.connect(os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite"))
    cursor = conn.cursor()
    
    cursor.execute("SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE FROM ZBOOKMARK ORDER BY ZCREATEDATE DESC")
    articles = cursor.fetchall()
    conn.close()
    
    # 加载分类规则
    import cubox_ai_processor as processor
    
    # 按分类组织文章
    categorized = {}
    
    for title, url, desc, createdate in articles:
        if not title:
            continue
            
        category = processor.classify_article(title, desc or "")
        if category is None or category == '🤖 待AI分类':
            continue  # 跳过待分类的
            
        if category not in categorized:
            categorized[category] = []
            
        categorized[category].append({
            'title': title,
            'url': url,
            'desc': desc or '',
            'date': createdate
        })
    
    # 输出统计
    print("📊 飞书知识库内容生成")
    print("="*60)
    
    total_processed = 0
    
    # 优先处理重点分类
    for category in PRIORITY_CATEGORIES:
        if category not in categorized:
            continue
            
        articles_list = categorized[category]
        doc_id = FEISHU_DOCS.get(category, '')
        
        print(f"\n📁 {category}")
        print(f"   文章数: {len(articles_list)}")
        print(f"   飞书文档: https://feishu.cn/docx/{doc_id}")
        
        # 生成内容文件
        output_file = f"~/.openclaw/workspace/feishu_export/{category.replace(' ', '_').replace('/', '_')}.md"
        os.makedirs(os.path.dirname(os.path.expanduser(output_file)), exist_ok=True)
        
        with open(os.path.expanduser(output_file), 'w', encoding='utf-8') as f:
            f.write(f"# {category} 知识库\n\n")
            f.write(f"> 共 {len(articles_list)} 篇文章\n")
            f.write(f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
            f.write("---\n\n")
            
            # 只生成前20篇的完整结构化模板（避免文件过大）
            for i, article in enumerate(articles_list[:20], 1):
                template = generate_ai_structure_template(
                    article['title'], 
                    article['url'], 
                    article['desc'], 
                    category
                )
                f.write(f"## 文章 {i}: {article['title']}\n\n")
                f.write(template)
                f.write("\n---\n\n")
            
            # 剩余文章只列标题
            if len(articles_list) > 20:
                f.write(f"## 剩余 {len(articles_list) - 20} 篇文章目录\n\n")
                for i, article in enumerate(articles_list[20:], 21):
                    f.write(f"{i}. [{article['title']}]({article['url']})\n")
        
        total_processed += len(articles_list)
    
    print(f"\n" + "="*60)
    print(f"✅ 完成！共处理 {total_processed} 篇文章")
    print(f"📂 文件位置: ~/.openclaw/workspace/feishu_export/")
    print("="*60)

if __name__ == "__main__":
    main()
