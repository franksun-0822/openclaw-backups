#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox增量同步器 - 只处理新收藏文章
=====================================
功能：每日自动同步Cubox新收藏文章到Obsidian，避免重复处理

使用方法:
    python3 cubox_incremental_sync.py

定时任务:
    0 18 * * * /usr/bin/python3 /Users/sunhongliang/.openclaw/workspace/tools/cubox_incremental_sync.py

特点:
    - 只处理当日/新增文章
    - 自动记录已处理文章，避免重复
    - 按照14个一级主题、52个二级主题分类
    - 生成Obsidian格式文件
"""

import sqlite3
import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path

# ============ 配置 ============
DB_PATH = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
# Obsidian 实际路径（iCloud中的认知笔记库）
OUTPUT_BASE = os.path.expanduser("~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox-V4")
STATE_FILE = Path.home() / ".openclaw/workspace/cubox_sync_state.json"
LOG_FILE = Path.home() / ".openclaw/workspace/logs" / f"cubox_incremental_{datetime.now().strftime('%Y%m%d')}.log"

# 分类体系（14个一级，52个二级）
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

# 关键词映射
KEYWORDS_MAP = {
    ("AI技术", "大模型应用"): ["ai", "gpt", "claude", "kimi", "llm", "大模型", "人工智能"],
    ("AI技术", "OpenClaw-Agent"): ["openclaw", "agent", "智能体", "mcp", "skill", "claw"],
    ("AI技术", "Prompt工程"): ["prompt", "提示词", "提示工程"],
    ("AI技术", "AI编程"): ["cursor", "trae", "vibe coding", "ai编程"],
    ("知识管理", "笔记方法"): ["obsidian", "cubox", "notion", "笔记", "知识管理"],
    ("职场成长", "领导力"): ["领导", "管理", "下属", "团队", "中层"],
    ("职场成长", "沟通表达"): ["沟通", "表达", "汇报", "演讲"],
    ("毛选智慧", "矛盾论"): ["毛选", "毛泽东", "矛盾论", "实践论"],
    ("兵法谋略", "孙子兵法"): ["孙子兵法", "谋略", "兵法"],
    ("认知思维", "批判性思维"): ["思维", "认知", "逻辑", "第一性原理"],
    ("效率方法", "SOP"): ["sop", "流程", "标准"],
    ("企业管理", "企业战略"): ["战略", "商业模式"],
    ("行业洞察", "供应链"): ["供应链", "srm", "采购"],
}

def log(message, level="INFO"):
    """记录日志"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    emoji = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️"}
    log_msg = f"[{timestamp}] {emoji.get(level, 'ℹ️')} {message}"
    print(log_msg)
    
    os.makedirs(LOG_FILE.parent, exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_msg + '\n')

def load_state():
    """加载同步状态（已处理的文章ID列表）"""
    if STATE_FILE.exists():
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "version": "1.0",
        "processed_ids": [],  # 已处理的文章ID列表
        "last_sync_time": None,
        "total_processed": 0
    }

def save_state(state):
    """保存同步状态"""
    os.makedirs(STATE_FILE.parent, exist_ok=True)
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def safe_filename(title):
    """生成安全的文件名"""
    filename = re.sub(r'[<>:"/\\|?*]', '', title)
    return filename[:80].strip() if filename else "untitled"

def classify_article(title, desc, url):
    """基于关键词进行智能分类"""
    text = (title + " " + (desc or "") + " " + url).lower()
    
    best_match = None
    best_score = 0
    
    for (cat1, cat2), keywords in KEYWORDS_MAP.items():
        score = sum(2 if kw in text else 0 for kw in keywords)
        if score > best_score:
            best_score = score
            best_match = (cat1, cat2)
    
    if best_match and best_score >= 2:
        confidence = min(0.95, 0.5 + best_score * 0.1)
        return (*best_match, confidence)
    
    return ("待分类", "待复核", 0.3)

def get_category_folder_name(cat1, cat2):
    """生成分类文件夹名"""
    cat1_index = list(CATEGORIES.keys()).index(cat1) + 1
    return f"{cat1_index:02d}-{cat1}/{cat2}"

def get_new_articles(state, hours=24):
    """
    获取新增文章（只获取最近hours小时内收藏且未处理过的文章）
    """
    if not os.path.exists(DB_PATH):
        log(f"Cubox数据库未找到: {DB_PATH}", "ERROR")
        return []
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 计算时间范围（最近hours小时）
    cutoff_time = datetime.now() - timedelta(hours=hours)
    cutoff_ts = cutoff_time.timestamp() + 978307200  # Apple epoch转换
    
    # 获取已处理的ID列表
    processed_ids = set(state.get("processed_ids", []))
    
    # 查询新文章
    cursor.execute("""
        SELECT 
            Z_PK,
            ZTITLE, 
            ZURL, 
            ZDESC, 
            ZARTICLEWORDCOUNT,
            datetime(ZCREATEDATE + 978307200, 'unixepoch') as created_date
        FROM ZBOOKMARK 
        WHERE ZCREATEDATE >= ?
        ORDER BY ZCREATEDATE DESC
    """, (cutoff_ts,))
    
    results = cursor.fetchall()
    conn.close()
    
    # 过滤掉已处理的
    new_articles = []
    for row in results:
        article_id = str(row[0])
        if article_id not in processed_ids:
            new_articles.append({
                "id": article_id,
                "title": row[1],
                "url": row[2],
                "desc": row[3],
                "wordcount": row[4],
                "created_date": row[5]
            })
    
    return new_articles

def generate_markdown(article):
    """生成Markdown文件内容"""
    title = article['title']
    url = article['url']
    desc = article.get('desc', '')
    wordcount = article.get('wordcount', 0)
    created_date = article['created_date']
    
    # 分类
    cat1, cat2, confidence = classify_article(title, desc, url)
    
    # 确定输出路径
    if confidence < 0.7:
        folder_path = OUTPUT_BASE / "00-待复核"
        status = "⚠️ 待复核"
    else:
        folder_path = OUTPUT_BASE / get_category_folder_name(cat1, cat2)
        status = "✓"
    
    # 确保目录存在
    folder_path.mkdir(parents=True, exist_ok=True)
    
    # 生成文件名
    filename = f"{safe_filename(title)}.md"
    filepath = folder_path / filename
    
    # 处理重名
    counter = 1
    while filepath.exists():
        filename = f"{safe_filename(title)}_{counter}.md"
        filepath = folder_path / filename
        counter += 1
    
    # 构建内容
    content = f"""---
title: {title}
url: {url}
category_1: {cat1}
category_2: {cat2}
confidence: {int(confidence * 100)}%
created_date: {created_date}
word_count: {wordcount or 0}
status: {status}
source: Cubox
sync_time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
---

# {title}

**分类**: {cat1} / {cat2}  
**置信度**: {int(confidence * 100)}%  
**收藏时间**: {created_date}  
**同步时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**原文链接**: [{url}]({url})

---

## 摘要

{desc or '暂无摘要'}

---

## 笔记

<!-- 在这里添加你的阅读笔记和思考 -->

"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath, cat1, cat2, confidence

def main():
    """主函数"""
    log("=" * 60)
    log("Cubox增量同步器启动")
    log("=" * 60)
    
    # 加载状态
    state = load_state()
    log(f"📊 已处理文章总数: {state.get('total_processed', 0)}")
    
    # 获取新文章（最近24小时）
    log("🔍 查询Cubox新文章...")
    new_articles = get_new_articles(state, hours=24)
    
    if not new_articles:
        log("✅ 没有新文章需要处理", "SUCCESS")
        return
    
    log(f"📥 发现 {len(new_articles)} 篇新文章")
    
    # 统计
    processed_count = 0
    stats_by_category = {}
    
    # 处理每篇文章
    for i, article in enumerate(new_articles, 1):
        try:
            filepath, cat1, cat2, confidence = generate_markdown(article)
            
            # 记录已处理
            state["processed_ids"].append(article['id'])
            state["total_processed"] += 1
            processed_count += 1
            
            # 统计
            cat_key = f"{cat1}/{cat2}"
            stats_by_category[cat_key] = stats_by_category.get(cat_key, 0) + 1
            
            log(f"  [{i}/{len(new_articles)}] {article['title'][:40]}... → {cat1}/{cat2}")
            
        except Exception as e:
            log(f"  ❌ 处理失败: {article['title'][:40]}... - {str(e)}", "ERROR")
    
    # 更新时间戳
    state["last_sync_time"] = datetime.now().isoformat()
    
    # 保存状态
    save_state(state)
    
    # 生成简要报告
    log("")
    log("=" * 60)
    log("✅ 增量同步完成", "SUCCESS")
    log(f"  处理文章: {processed_count}/{len(new_articles)}")
    log(f"  累计处理: {state['total_processed']} 篇")
    
    if stats_by_category:
        log("  分类分布:")
        for cat, count in sorted(stats_by_category.items(), key=lambda x: -x[1])[:5]:
            log(f"    - {cat}: {count} 篇")
    
    log(f"  输出目录: {OUTPUT_BASE}")
    log("=" * 60)

if __name__ == "__main__":
    main()
