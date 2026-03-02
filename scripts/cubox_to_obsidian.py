#!/usr/bin/env python3
"""
Cubox → Obsidian 自动迁移脚本
每天晚上9点执行，将当日 Cubox 收藏迁移到 Obsidian 并按主题分类
"""

import os
import sys
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import re

# 配置
CONFIG = {
    # Cubox 数据库路径（会尝试多个可能的位置）
    'cubox_db_paths': [
        os.path.expanduser('~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite'),
        os.path.expanduser('~/Library/Group Containers/group.com.guaiqi.cubox/cubox_database_v2.db'),
        os.path.expanduser('~/Library/Group Containers/group.com.guaiqi.cubox/cubox.db'),
    ],
    # Obsidian 知识库路径
    'obsidian_vault_path': os.path.expanduser('~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库'),
    # 分类目录
    'classification_path': os.path.expanduser('~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入/🤖 智能分类'),
    # 报告保存路径
    'report_path': os.path.expanduser('~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入'),
}

# 25个主题分类及关键词映射
CLASSIFICATION_MAP = {
    '⚙️ 流程管理': ['流程', 'SOP', '标准化', '规范', '制度', 'workflow', 'process'],
    '⚡ OpenClaw': ['openclaw', 'claw', 'agent', '自动化', '工作流'],
    '🌐 系统思维': ['系统', 'system', '整体性', '反馈', '回路', '道法术器', '系统性'],
    '🎭 谋略与权术': ['谋略', '权术', '政治', '博弈', '策略', '三十六计'],
    '🎯 逻辑思维': ['逻辑', '推理', '思维', 'critical thinking', '论证'],
    '🏢 组织与HR': ['组织', 'HR', '人力', '招聘', '绩效', '团队', '组织架构'],
    '💬 人性与沟通': ['人性', '沟通', '情商', '人际关系', 'psychology', '心理'],
    '💻 编程开发': ['编程', '代码', '开发', '算法', 'python', 'javascript', 'coding'],
    '💼 职场与管理': ['职场', '管理', 'leadership', '领导力', '汇报', '晋升'],
    '📊 汇报与演示': ['汇报', 'PPT', '演示', '演讲', 'presentation', '可视化'],
    '📕 毛选与战略': ['毛选', '毛泽东', '战略', '持久战', '矛盾论', '实践论'],
    '📖 学习与阅读': ['学习', '阅读', '读书', '方法', '笔记', '知识管理'],
    '📗 孙子兵法': ['孙子兵法', '孙武', '战争', '军事'],
    '📚 书籍推荐': ['书单', '推荐', '好书', '必读书'],
    '📜 资治通鉴与历史': ['历史', '资治通鉴', '史记', '古代', '朝代'],
    '📝 Obsidian与笔记': ['obsidian', '笔记', 'markdown', '知识库', '第二大脑'],
    '📦 供应链': ['供应链', '采购', '物流', '库存', '供应商', 'SCM'],
    '📱 产品与运营': ['产品', '运营', 'PM', '增长', '用户', '需求', '互联网'],
    '🔍 底层逻辑': ['底层', '本质', '第一性原理', '原理', '模型'],
    '🖥️ NAS与工具': ['NAS', '工具', '软件', '效率', 'app', 'docker'],
    '🚀 创业与商业': ['创业', '商业', '商业模式', '融资', '投资', 'startup'],
    '🤖 AI与大模型': ['AI', '人工智能', '大模型', 'LLM', 'GPT', 'claude', 'chatgpt'],
    '🤖 扣子Coze': ['coze', '扣子', 'bot', '工作流', 'bot'],
    '🧠 认知与心理': ['认知', '心理学', '行为', '决策', 'bias', '偏差'],
    '📄 其他文章': []  # 默认分类
}

def find_cubox_db():
    """查找 Cubox 数据库文件"""
    for path in CONFIG['cubox_db_paths']:
        if os.path.exists(path):
            print(f"✅ 找到 Cubox 数据库: {path}")
            return path
    return None

def convert_cocoa_timestamp(cocoa_timestamp):
    """将 Cocoa/Apple 时间戳转换为 datetime"""
    if not cocoa_timestamp:
        return None
    # Cocoa 时间戳是从 2001-01-01 开始的秒数
    cocoa_epoch = datetime(2001, 1, 1)
    return cocoa_epoch + timedelta(seconds=cocoa_timestamp)

def get_today_cubox_articles(db_path):
    """获取今日收藏的 Cubox 文章"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取今日开始时间戳（Cocoa 格式）
        now = datetime.now()
        today = datetime(now.year, now.month, now.day)
        cocoa_epoch = datetime(2001, 1, 1)
        today_cocoa = (today - cocoa_epoch).total_seconds()
        
        query = """
            SELECT 
                Z_PK,
                ZTITLE,
                ZDESC,
                ZCONTENT,
                ZURL,
                ZCREATEDATE,
                ZARTICLENAME
            FROM ZBOOKMARK 
            WHERE ZCREATEDATE >= ? 
            ORDER BY ZCREATEDATE DESC
        """
        
        cursor.execute(query, (today_cocoa,))
        rows = cursor.fetchall()
        
        articles = []
        for row in rows:
            create_date = convert_cocoa_timestamp(row[5])
            articles.append({
                'id': row[0],
                'title': row[1] or row[6] or '无标题',  # 优先使用 ZTITLE，否则 ZARTICLENAME
                'description': row[2] or '',
                'content': row[3] or '',
                'url': row[4] or '',
                'create_time': create_date.isoformat() if create_date else now.isoformat(),
            })
        
        conn.close()
        return articles
        
    except Exception as e:
        print(f"❌ 查询 Cubox 数据库失败: {e}")
        return []

def classify_article(article):
    """根据内容智能分类"""
    text = f"{article['title']} {article['description']} {article['content']}".lower()
    
    for category, keywords in CLASSIFICATION_MAP.items():
        if category == '📄 其他文章':
            continue
        
        for keyword in keywords:
            if keyword.lower() in text:
                return category
    
    return '📄 其他文章'

def is_article_already_imported(article_title, category):
    """检查文章是否已导入（防重复）"""
    # 清理标题作为文件名
    safe_title = re.sub(r'[\\/*?:"<>|]', '_', article_title)
    category_path = os.path.join(CONFIG['classification_path'], category)
    
    if not os.path.exists(category_path):
        return False
    
    # 检查是否存在相同标题的文件
    for filename in os.listdir(category_path):
        if filename.endswith('.md'):
            # 比较文件名（去掉数字后缀）
            existing_title = filename[:-3]  # 去掉 .md
            existing_base = re.sub(r'_\d+$', '', existing_title)
            new_base = re.sub(r'_\d+$', '', safe_title)
            if existing_base == new_base:
                return True
    
    return False

def generate_obsidian_note(article, category):
    """生成 Obsidian 格式的笔记"""
    now = datetime.now().strftime('%Y-%m-%d')
    title = re.sub(r'[\\/*?:"<>|]', '_', article['title'])
    
    # 如果文件已存在，添加数字后缀
    category_path = os.path.join(CONFIG['classification_path'], category)
    filepath = os.path.join(category_path, f"{title}.md")
    
    counter = 1
    while os.path.exists(filepath):
        filepath = os.path.join(category_path, f"{title}_{counter}.md")
        counter += 1
    
    content = f"""---
title: "{article['title']}"
source: "{article['url']}"
category: "{category}"
cubox_id: "{article['id']}"
import_date: "{now}"
---

# {article['title']}

> 原文链接: [{article['url']}]({article['url']})
> 
> 分类: {category}
> 
> 收藏时间: {datetime.fromisoformat(article['create_time']).strftime('%Y-%m-%d %H:%M:%S')}

## 摘要

{article['description'] or '暂无摘要'}

## 内容

{article['content'] or '内容待整理...'}

## 关联思考

- 
- 

## 行动项

- [ ] 
"""
    
    return filepath, content

def save_note_to_obsidian(filepath, content):
    """保存笔记到 Obsidian"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    return filepath

def generate_report(articles, classified_articles):
    """生成迁移报告"""
    now = datetime.now()
    date_str = now.strftime('%Y%m%d')
    report_filename = f"📊 同步报告_{date_str}.md"
    
    # 统计各分类数量
    category_stats = {}
    for article in classified_articles:
        cat = article['category']
        category_stats[cat] = category_stats.get(cat, 0) + 1
    
    # 生成报告内容
    report_content = f"""---
title: "Cubox 同步报告"
date: "{now.strftime('%Y-%m-%d')}"
---

# 📊 Cubox → Obsidian 同步报告

**同步时间**: {now.strftime('%Y-%m-%d %H:%M:%S')}

**今日共迁移**: {len(articles)} 篇文章

**跳过的重复文章**: {len([a for a in classified_articles if a.get('skipped')])} 篇

---

## 📁 分类统计

| 分类 | 数量 |
|------|------|
"""
    
    for cat, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True):
        report_content += f"| {cat} | {count} |\n"
    
    report_content += """
---

## 📚 迁移详情

"""
    
    for idx, article in enumerate(classified_articles, 1):
        status = "✅ 已导入" if not article.get('skipped') else "⏭️ 已跳过（重复）"
        report_content += f"""
### {idx}. {article['title']}
- **状态**: {status}
- **分类**: {article['category']}
- **原文**: [链接]({article['url']})
"""
        if not article.get('skipped'):
            report_content += f"- **保存路径**: `{article['saved_path']}`\n"
    
    report_content += """
---

## ✅ 下一步行动

- [ ] 阅读并整理今日迁移的文章
- [ ] 添加个人思考和关联
- [ ] 更新相关主题的索引笔记

---

*自动生成的同步报告 - 招财 🐾*
"""
    
    report_path = os.path.join(CONFIG['report_path'], report_filename)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    return report_path

def main():
    print("🐾 开始 Cubox → Obsidian 同步任务...")
    print(f"⏰ 执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 1. 查找 Cubox 数据库
    db_path = find_cubox_db()
    if not db_path:
        print("❌ 未找到 Cubox 数据库")
        print("尝试检查以下路径:")
        for path in CONFIG['cubox_db_paths']:
            print(f"  - {path}")
        return
    
    # 2. 获取今日 Cubox 文章
    print("📥 正在获取今日 Cubox 收藏...")
    articles = get_today_cubox_articles(db_path)
    
    if not articles:
        print("ℹ️ 今日没有新的 Cubox 收藏")
        # 生成空报告
        report_path = generate_report([], [])
        print(f"✅ 空报告已生成: {report_path}")
        return
    
    print(f"📚 找到 {len(articles)} 篇今日收藏文章")
    
    # 3. 分类并生成笔记
    classified_articles = []
    imported_count = 0
    skipped_count = 0
    
    for article in articles:
        # 智能分类
        category = classify_article(article)
        
        # 检查是否已存在
        if is_article_already_imported(article['title'], category):
            print(f"⏭️ 跳过（已存在）: {article['title']}")
            classified_articles.append({
                **article,
                'category': category,
                'skipped': True
            })
            skipped_count += 1
            continue
        
        print(f"📝 处理: {article['title']} → {category}")
        
        # 生成 Obsidian 笔记
        filepath, content = generate_obsidian_note(article, category)
        
        # 保存到 Obsidian
        saved_path = save_note_to_obsidian(filepath, content)
        print(f"✅ 已保存: {saved_path}")
        
        classified_articles.append({
            **article,
            'category': category,
            'saved_path': saved_path,
            'skipped': False
        })
        imported_count += 1
    
    # 4. 生成迁移报告
    report_path = generate_report(articles, classified_articles)
    print(f"📊 同步报告已生成: {report_path}")
    
    print('\n🎉 同步任务完成！')
    print(f"📈 共处理 {len(articles)} 篇文章:")
    print(f"   ✅ 新导入: {imported_count} 篇")
    print(f"   ⏭️ 已跳过（重复）: {skipped_count} 篇")
    
    # 输出分类统计
    categories = set(a['category'] for a in classified_articles)
    print(f"📁 涉及 {len(categories)} 个分类")

if __name__ == '__main__':
    main()
