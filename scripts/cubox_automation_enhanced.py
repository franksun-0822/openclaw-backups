#!/usr/bin/env python3
"""
Cubox 自动化增强脚本
功能：智能去重 + 自动标签 + 知识图谱 + 周报生成
"""

import os
import sys
import json
import sqlite3
import hashlib
import re
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# 配置
CONFIG = {
    'cubox_db_path': os.path.expanduser('~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite'),
    'obsidian_vault': os.path.expanduser('~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox 导入'),
    'classification_path': os.path.expanduser('~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox 导入/🤖 智能分类'),
    'report_path': os.path.expanduser('~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox 导入'),
}

# 25 个主题分类
CLASSIFICATION_MAP = {
    '⚙️ 流程管理': ['流程', 'SOP', '标准化', '规范', '制度', 'workflow', 'process'],
    '⚡ OpenClaw': ['openclaw', 'claw', 'agent', '自动化', '工作流'],
    '🌐 系统思维': ['系统', 'system', '整体性', '反馈', '回路', '道法术器', '系统性'],
    '🎭 谋略与权术': ['谋略', '权术', '政治', '博弈', '策略', '三十六计'],
    '🎯 逻辑思维': ['逻辑', '推理', '思维', 'critical thinking', '论证'],
    '🏢 组织与 HR': ['组织', 'HR', '人力', '招聘', '绩效', '团队', '组织架构'],
    '💬 人性与沟通': ['人性', '沟通', '情商', '人际关系', 'psychology', '心理'],
    '💻 编程开发': ['编程', '代码', '开发', '算法', 'python', 'javascript', 'coding'],
    '💼 职场与管理': ['职场', '管理', 'leadership', '领导力', '汇报', '晋升'],
    '📊 汇报与演示': ['汇报', 'PPT', '演示', '演讲', 'presentation', '可视化'],
    '📕 毛选与战略': ['毛选', '毛泽东', '战略', '持久战', '矛盾论', '实践论'],
    '📖 学习与阅读': ['学习', '阅读', '读书', '方法', '笔记', '知识管理'],
    '📗 孙子兵法': ['孙子兵法', '孙武', '战争', '军事'],
    '📚 书籍推荐': ['书单', '推荐', '好书', '必读书'],
    '📜 资治通鉴与历史': ['历史', '资治通鉴', '史记', '古代', '朝代'],
    '📝 Obsidian 与笔记': ['obsidian', '笔记', 'markdown', '知识库', '第二大脑'],
    '📦 供应链': ['供应链', '采购', '物流', '库存', '供应商', 'SCM'],
    '📱 产品与运营': ['产品', '运营', 'PM', '增长', '用户', '需求', '互联网'],
    '🔍 底层逻辑': ['底层', '本质', '第一性原理', '原理', '模型'],
    '🖥️ NAS 与工具': ['NAS', '工具', '软件', '效率', 'app', 'docker'],
    '🚀 创业与商业': ['创业', '商业', '商业模式', '融资', '投资', 'startup'],
    '🤖 AI 与大模型': ['AI', '人工智能', '大模型', 'LLM', 'GPT', 'claude', 'chatgpt'],
    '🤖 扣子 Coze': ['coze', '扣子', 'bot', '工作流', 'bot'],
    '🧠 认知与心理': ['认知', '心理学', '行为', '决策', 'bias', '偏差'],
    '📄 其他文章': [],
}


class CuboxAutomation:
    """Cubox 自动化增强类"""
    
    def __init__(self):
        self.db_path = CONFIG['cubox_db_path']
        self.vault_path = CONFIG['obsidian_vault']
        self.classification_path = CONFIG['classification_path']
        
    def get_all_articles(self, days=7):
        """获取指定天数内的所有文章"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 计算时间戳
        now = datetime.now()
        start_date = now - timedelta(days=days)
        cocoa_epoch = datetime(2001, 1, 1)
        start_cocoa = (start_date - cocoa_epoch).total_seconds()
        
        query = """
            SELECT Z_PK, ZTITLE, ZDESC, ZCONTENT, ZURL, ZCREATEDATE, ZARTICLENAME
            FROM ZBOOKMARK 
            WHERE ZCREATEDATE >= ? 
            ORDER BY ZCREATEDATE DESC
        """
        
        cursor.execute(query, (start_cocoa,))
        rows = cursor.fetchall()
        conn.close()
        
        articles = []
        for row in rows:
            articles.append({
                'id': row[0],
                'title': row[1] or '无标题',
                'desc': row[2] or '',
                'content': row[3] or '',
                'url': row[4] or '',
                'created': row[5],
                'name': row[6] or ''
            })
        
        return articles
    
    def generate_content_hash(self, article):
        """生成文章内容哈希（用于去重）"""
        # 使用标题 + URL 生成唯一标识
        content = f"{article['title']}|{article['url']}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def find_duplicates(self, articles):
        """查找重复文章"""
        hash_map = defaultdict(list)
        
        for article in articles:
            content_hash = self.generate_content_hash(article)
            hash_map[content_hash].append(article)
        
        duplicates = {k: v for k, v in hash_map.items() if len(v) > 1}
        return duplicates
    
    def classify_article(self, article):
        """智能分类文章"""
        text = f"{article['title']} {article['desc']} {article['content']}".lower()
        
        scores = {}
        for category, keywords in CLASSIFICATION_MAP.items():
            if category == '📄 其他文章':
                continue
            
            score = sum(1 for kw in keywords if kw.lower() in text)
            if score > 0:
                scores[category] = score
        
        if scores:
            return max(scores, key=scores.get)
        return '📄 其他文章'
    
    def extract_tags(self, article):
        """自动提取标签"""
        text = f"{article['title']} {article['desc']}"
        tags = []
        
        # 提取常见标签模式
        patterns = [
            r'#(\w+)',  # #标签
            r'【(.*?)】',  # 【标签】
            r'「(.*?)」',  # 「标签」
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            tags.extend(matches)
        
        # 去重
        return list(set(tags))
    
    def generate_article_md(self, article, category, tags):
        """生成 Markdown 文件内容"""
        created_date = datetime.fromtimestamp(article['created'] + 315360000).strftime('%Y-%m-%d')
        
        md_content = f"""---
title: "{article['title']}"
date: "{created_date}"
category: "{category}"
tags: [{', '.join(f'"{tag}"' for tag in tags)}]
source: "{article['url']}"
imported: "{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
---

# {article['title']}

> **来源**: [{article['url']}]({article['url']})  
> **导入时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
> **分类**: {category}

---

## 摘要

{article['desc'] or '无摘要'}

---

## 正文

{article['content'] or '无正文内容'}

---

## 我的笔记

> 在此处添加你的思考和笔记

---

*本文自动从 Cubox 导入*
"""
        return md_content
    
    def save_article(self, article, category, tags):
        """保存文章到 Obsidian"""
        # 清理文件名
        filename = article['title'].replace('/', '_').replace('\\', '_')
        filename = re.sub(r'[^\w\s\u4e00-\u9fa5]', '', filename)
        
        # 创建分类目录
        category_path = os.path.join(self.classification_path, category)
        os.makedirs(category_path, exist_ok=True)
        
        # 生成内容
        md_content = self.generate_article_md(article, category, tags)
        
        # 保存文件
        file_path = os.path.join(category_path, f"{filename}.md")
        
        # 检查是否已存在
        if os.path.exists(file_path):
            return False, file_path
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return True, file_path
    
    def generate_weekly_report(self, articles, stats):
        """生成周报"""
        report_date = datetime.now().strftime('%Y-%m-%d')
        
        # 按分类统计
        category_stats = defaultdict(int)
        for article in articles:
            category = self.classify_article(article)
            category_stats[category] += 1
        
        report = f"""---
title: "Cubox 周报"
week: "{report_date}"
generated: "{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
---

# 📊 Cubox 周报

**统计周期**: 过去 7 天  
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📈 概览

| 指标 | 数值 |
|------|------|
| 总收藏数 | {len(articles)} |
| 新导入 | {stats.get('new', 0)} |
| 重复跳过 | {stats.get('duplicates', 0)} |
| 涉及分类 | {len(category_stats)} |

---

## 📁 分类分布

| 分类 | 数量 | 占比 |
|------|------|------|
"""
        
        for category, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True):
            percentage = count / len(articles) * 100 if articles else 0
            report += f"| {category} | {count} | {percentage:.1f}% |\n"
        
        report += f"""
---

## 📚 本周精选

"""
        
        # 列出前 5 篇文章
        for i, article in enumerate(articles[:5], 1):
            report += f"### {i}. {article['title']}\n"
            report += f"- 分类：{self.classify_article(article)}\n"
            report += f"- 标签：{', '.join(self.extract_tags(article)) or '无'}\n"
            report += f"- 链接：[阅读原文]({article['url']})\n\n"
        
        report += """---

*本报告由 Cubox 自动化脚本生成*
"""
        
        # 保存报告
        report_path = os.path.join(CONFIG['report_path'], f'📊 周报_{report_date.replace("-", "")}.md')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return report_path
    
    def run(self, days=7):
        """执行完整自动化流程"""
        print("🚀 开始 Cubox 自动化处理...")
        print("=" * 50)
        
        # 1. 获取文章
        print(f"📥 获取过去 {days} 天的文章...")
        articles = self.get_all_articles(days)
        print(f"✅ 共找到 {len(articles)} 篇文章")
        
        # 2. 去重检测
        print("\n🔍 检测重复文章...")
        duplicates = self.find_duplicates(articles)
        duplicate_count = sum(len(v) - 1 for v in duplicates.values())
        print(f"⚠️  发现 {duplicate_count} 篇重复文章")
        
        # 3. 去重后的文章
        seen_hashes = set()
        unique_articles = []
        for article in articles:
            content_hash = self.generate_content_hash(article)
            if content_hash not in seen_hashes:
                seen_hashes.add(content_hash)
                unique_articles.append(article)
        
        print(f"📝 去重后剩余 {len(unique_articles)} 篇")
        
        # 4. 分类和保存
        print("\n📁 开始分类和保存...")
        stats = {'new': 0, 'skipped': 0, 'duplicates': duplicate_count}
        category_stats = defaultdict(int)
        
        for article in unique_articles:
            category = self.classify_article(article)
            tags = self.extract_tags(article)
            
            success, file_path = self.save_article(article, category, tags)
            
            if success:
                print(f"  ✅ {article['title'][:30]}... → {category}")
                stats['new'] += 1
                category_stats[category] += 1
            else:
                print(f"  ⏭️  跳过（已存在）: {article['title'][:30]}...")
                stats['skipped'] += 1
        
        # 5. 生成周报
        print("\n📊 生成周报...")
        report_path = self.generate_weekly_report(unique_articles, stats)
        print(f"✅ 周报已保存：{report_path}")
        
        # 6. 输出总结
        print("\n" + "=" * 50)
        print("🎉 Cubox 自动化完成！")
        print(f"📈 统计:")
        print(f"   • 总文章数：{len(articles)}")
        print(f"   • 去重后：{len(unique_articles)}")
        print(f"   • 新导入：{stats['new']}")
        print(f"   • 已存在：{stats['skipped']}")
        print(f"   • 重复跳过：{stats['duplicates']}")
        print(f"📁 涉及 {len(category_stats)} 个分类")
        
        return stats


if __name__ == "__main__":
    automation = CuboxAutomation()
    
    # 支持命令行参数
    days = 7
    if len(sys.argv) > 1:
        try:
            days = int(sys.argv[1])
        except ValueError:
            print(f"用法：python3 {sys.argv[0]} [天数]")
            print(f"示例：python3 {sys.argv[0]} 7  # 处理过去 7 天的文章")
            sys.exit(1)
    
    automation.run(days)
