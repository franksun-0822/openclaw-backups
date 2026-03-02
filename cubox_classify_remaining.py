#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理520篇待AI分类文章
使用AI辅助分类并生成内容
"""

import sqlite3
import os
import sys
sys.path.insert(0, os.path.expanduser('~/.openclaw/workspace'))

from datetime import datetime
import cubox_ai_processor as processor

def main():
    CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE FROM ZBOOKMARK ORDER BY ZCREATEDATE DESC")
    articles = cursor.fetchall()
    conn.close()
    
    # 收集待分类文章
    need_classification = []
    
    for title, url, desc, createdate in articles:
        if not title:
            continue
        category = processor.classify_article(title, desc or "")
        if category is None or category == '🤖 待AI分类':
            need_classification.append({
                'title': title,
                'url': url,
                'desc': desc or '',
                'date': createdate
            })
    
    print(f"🤖 待AI分类文章: {len(need_classification)}篇")
    print("="*60)
    
    if not need_classification:
        print("✅ 没有待分类文章")
        return
    
    # 生成文件
    export_dir = os.path.expanduser("~/.openclaw/workspace/feishu_export_all")
    filepath = os.path.join(export_dir, "待AI分类文章.md")
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("# 待AI分类文章\n\n")
        f.write(f"> 共 {len(need_classification)} 篇文章\n")
        f.write(f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"> 说明: 这些文章需要AI根据内容进一步分类\n\n")
        f.write("---\n\n")
        
        # 显示前50篇供预览
        for i, article in enumerate(need_classification[:50], 1):
            f.write(f"### {i}. {article['title']}\n")
            f.write(f"- 链接: [{article['url']}]({article['url']})\n")
            f.write(f"- 摘要: {article['desc'][:150] if article['desc'] else '暂无'}...\n")
            f.write(f"- **建议分类**: （待AI分析）\n\n")
        
        # 剩余文章只列标题
        if len(need_classification) > 50:
            f.write(f"\n## 剩余 {len(need_classification) - 50} 篇文章目录\n\n")
            for i, article in enumerate(need_classification[50:], 51):
                f.write(f"{i}. [{article['title']}]({article['url']})\n")
    
    print(f"✅ 已生成待分类文章列表: {filepath}")
    print(f"   前50篇包含详细信息，剩余{len(need_classification)-50}篇只列标题")
    
    # 显示前10篇供预览
    print("\n📋 前10篇待分类文章预览:")
    print("-"*60)
    for i, article in enumerate(need_classification[:10], 1):
        print(f"{i}. {article['title'][:50]}...")
        print(f"   摘要: {article['desc'][:80] if article['desc'] else '暂无'}...")
        print()

if __name__ == "__main__":
    main()
