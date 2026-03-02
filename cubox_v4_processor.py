#!/usr/bin/env python3
"""
Cubox V4.0 分类处理器
分批处理，支持断点续传
"""

import sqlite3
import json
import os
import time
from datetime import datetime

# 配置
DB_PATH = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
OUTPUT_DIR = os.path.expanduser("~/.openclaw/workspace/cubox-v4-output")
BATCH_SIZE = 50  # 每批处理数量
PROGRESS_FILE = os.path.join(OUTPUT_DIR, "progress.json")

# 分类体系
CATEGORIES = {
    "AI技术": ["大模型应用", "OpenClaw-Agent", "Prompt工程", "AI编程", "AI产品", "AI商业"],
    "知识管理": ["笔记方法", "阅读技巧", "知识库搭建", "学习科学", "信息筛选"],
    "职场成长": ["领导力", "沟通表达", "述职汇报", "升职加薪", "职场认知"],
    "毛选智慧": ["矛盾论", "实践论", "战略思维", "调查研究", "群众路线"],
    "兵法谋略": ["孙子兵法", "做局布局", "博弈论", "竞争策略"],
    "认知思维": ["批判性思维", "逻辑推理", "心理学", "决策模型", "心智模式"],
    "效率方法": ["SOP", "ITIL", "效率工具", "项目管理", "时间管理"],
    "技术开发": ["系统设计", "架构设计", "开源项目", "编程语言", "DevOps"],
    "内容创作": ["自媒体", "短视频", "文案写作", "个人IP", "内容策略"],
    "企业管理": ["企业战略", "组织建设", "人才管理", "企业文化", "商业模式"],
    "投资理财": ["股票投资", "资产配置", "风险管理", "财报分析", "宏观趋势"],
    "行业洞察": ["供应链", "SaaS", "市场趋势", "行业研究", "竞争分析"],
    "个人成长": ["习惯养成", "目标管理", "精力管理", "心智提升", "自我认知"],
    "经典阅读": ["书籍精华", "阅读心得", "经典解读", "作者专题"]
}

def load_progress():
    """加载进度"""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, 'r') as f:
            return json.load(f)
    return {"processed": 0, "failed": [], "results": []}

def save_progress(progress):
    """保存进度"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(PROGRESS_FILE, 'w') as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)

def get_articles_batch(offset, limit):
    """获取一批文章"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ZTITLE, ZURL, ZDESC, ZARTICLEWORDCOUNT,
               datetime(ZCREATEDATE + 978307200, 'unixepoch') as created_date
        FROM ZBOOKMARK 
        ORDER BY ZCREATEDATE DESC
        LIMIT ? OFFSET ?
    """, (limit, offset))
    results = cursor.fetchall()
    conn.close()
    return results

def classify_article(title, desc, url):
    """
    文章分类（简化版，实际会用AI分析）
    返回: (一级分类, 二级分类, 置信度)
    """
    text = (title + " " + (desc or "")).lower()
    
    # 关键词匹配（初步筛选）
    keywords_map = {
        ("AI技术", "大模型应用"): ["ai", "gpt", "claude", "kimi", "llm", "大模型", "人工智能"],
        ("AI技术", "OpenClaw-Agent"): ["openclaw", "agent", "智能体", "mcp", "skill"],
        ("毛选智慧", "矛盾论"): ["毛选", "毛泽东", "矛盾论", "实践论"],
        ("兵法谋略", "孙子兵法"): ["孙子兵法", "谋略", "做局", "布局"],
        ("职场成长", "领导力"): ["领导", "管理", "职场", "升职", "下属"],
        ("知识管理", "笔记方法"): ["笔记", "obsidian", "cubox", "知识管理", "收藏"],
        ("认知思维", "批判性思维"): ["思维", "认知", "逻辑", "心理学"],
        ("企业管理", "企业战略"): ["战略", "组织", "企业文化", "商业模式"],
        ("行业洞察", "供应链"): ["供应链", "srm", "采购", "供应商"],
    }
    
    for (cat1, cat2), keywords in keywords_map.items():
        if any(kw in text for kw in keywords):
            return cat1, cat2, 0.8
    
    # 默认分类
    return "待分类", "待复核", 0.3

if __name__ == "__main__":
    progress = load_progress()
    total = 3878
    
    print(f"Cubox V4.0 分类处理器")
    print(f"总计: {total} 篇文章")
    print(f"已处理: {progress['processed']} 篇")
    print(f"剩余: {total - progress['processed']} 篇")
    print("-" * 50)
    
    # 获取下一批
    offset = progress['processed']
    if offset >= total:
        print("✅ 所有文章已处理完成！")
    else:
        batch = get_articles_batch(offset, BATCH_SIZE)
        print(f"正在处理第 {offset+1} - {offset+len(batch)} 篇...")
        
        for i, (title, url, desc, wordcount, created) in enumerate(batch, 1):
            cat1, cat2, confidence = classify_article(title, desc, url)
            progress['results'].append({
                "title": title,
                "url": url,
                "category_1": cat1,
                "category_2": cat2,
                "confidence": confidence,
                "created": created
            })
            progress['processed'] += 1
            print(f"  [{i}/{len(batch)}] {title[:40]}... -> {cat1}/{cat2} ({confidence:.0%})")
        
        save_progress(progress)
        print(f"\n✅ 本批完成，已保存进度")
        print(f"总进度: {progress['processed']}/{total} ({progress['processed']/total:.1%})")
