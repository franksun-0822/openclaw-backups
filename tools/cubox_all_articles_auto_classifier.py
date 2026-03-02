#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox全部文章自动化整理 - V4.0
================================
功能：自动从Cubox数据库导出文章，进行AI深度分类，生成Obsidian知识库

使用方法：
    python3 cubox_all_articles_auto_classifier.py

输出：
    ~/Obsidian/Cubox-V4/ 目录下的分类文章

定时任务配置（crontab）：
    # 每周日凌晨2点自动运行
    0 2 * * 0 /usr/bin/python3 /Users/sunhongliang/.openclaw/workspace/tools/cubox_all_articles_auto_classifier.py >> /tmp/cubox_auto.log 2>&1
"""

import sqlite3
import json
import os
import re
import time
from datetime import datetime, timedelta
from pathlib import Path

# ============ 配置 ============
DB_PATH = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
# Obsidian 实际路径（iCloud中的认知笔记库）
OUTPUT_BASE = os.path.expanduser("~/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox-V4")
LOG_FILE = os.path.expanduser("~/.openclaw/workspace/logs/cubox_auto_" + datetime.now().strftime("%Y%m%d") + ".log")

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

# 关键词映射（用于快速分类）
KEYWORDS_MAP = {
    # AI技术
    ("AI技术", "大模型应用"): ["ai", "gpt", "claude", "kimi", "llm", "大模型", "人工智能", "aigc", "生成式"],
    ("AI技术", "OpenClaw-Agent"): ["openclaw", "agent", "智能体", "mcp", "skill", "claw", "gateway"],
    ("AI技术", "Prompt工程"): ["prompt", "提示词", "提示工程", "角色扮演"],
    ("AI技术", "AI编程"): ["cursor", "trae", "vibe coding", "ai编程", "代码生成"],
    
    # 知识管理
    ("知识管理", "笔记方法"): ["obsidian", "cubox", "notion", "笔记", "知识管理", "收藏"],
    ("知识管理", "阅读技巧"): ["阅读", "速读", "精读", "读书", "书单"],
    ("知识管理", "知识库搭建"): ["知识库", "第二大脑", "知识图谱", "zettelkasten"],
    
    # 职场成长
    ("职场成长", "领导力"): ["领导", "管理", "下属", "团队", "带人", "中层"],
    ("职场成长", "沟通表达"): ["沟通", "表达", "汇报", "演讲", "话术"],
    ("职场成长", "升职加薪"): ["升职", "加薪", "晋升", "述职", "绩效"],
    ("职场成长", "职场认知"): ["职场", "工作", "同事", "老板", "办公室"],
    
    # 毛选智慧
    ("毛选智慧", "矛盾论"): ["毛选", "毛泽东", "矛盾论", "实践论", "辩证法"],
    ("毛选智慧", "战略思维"): ["持久战", "战略", "全局", "长期主义"],
    ("毛选智慧", "调查研究"): ["调查", "研究", "实事求是", "群众路线"],
    
    # 兵法谋略
    ("兵法谋略", "孙子兵法"): ["孙子兵法", "谋略", "计策", "兵法"],
    ("兵法谋略", "做局布局"): ["做局", "布局", "设局", "破局", "格局"],
    ("兵法谋略", "博弈论"): ["博弈", "策略", "纳什均衡", "囚徒困境"],
    
    # 认知思维
    ("认知思维", "批判性思维"): ["思维", "认知", "思考", "逻辑", "第一性原理"],
    ("认知思维", "心理学"): ["心理学", "心理", "情绪", "动机", "潜意识"],
    ("认知思维", "决策模型"): ["决策", "选择", "判断", "模型", "框架"],
    
    # 效率方法
    ("效率方法", "SOP"): ["sop", "流程", "标准", "规范"],
    ("效率方法", "效率工具"): ["工具", "软件", "app", "自动化", "脚本"],
    ("效率方法", "时间管理"): ["时间", "番茄", "gtd", "日程", "计划"],
    
    # 企业管理
    ("企业管理", "企业战略"): ["战略", "商业模式", "竞争", "护城河"],
    ("企业管理", "组织建设"): ["组织", "架构", "架构师", "组织设计"],
    ("企业管理", "人才管理"): ["人才", "招聘", "hr", "人力资源", "绩效"],
    
    # 行业洞察
    ("行业洞察", "供应链"): ["供应链", "srm", "采购", "供应商", "库存"],
    ("行业洞察", "SaaS"): ["saas", "b2b", "企业服务", "软件服务"],
    
    # 个人成长
    ("个人成长", "习惯养成"): ["习惯", "自律", "坚持", "打卡"],
    ("个人成长", "目标管理"): ["目标", "okr", "计划", "愿景"],
    
    # 经典阅读
    ("经典阅读", "书籍精华"): ["读书笔记", "读后感", "书评", "精华"],
    ("经典阅读", "经典解读"): ["解读", "精读", "重读", "再读"],
}

# ============ 工具函数 ============

def log(message):
    """记录日志"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_msg = f"[{timestamp}] {message}"
    print(log_msg)
    
    # 确保日志目录存在
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_msg + '\n')

def safe_filename(title):
    """生成安全的文件名"""
    # 移除非法字符
    filename = re.sub(r'[<>:"/\\|?*]', '', title)
    # 限制长度
    filename = filename[:100].strip()
    return filename if filename else "untitled"

def classify_article(title, desc, url):
    """
    基于标题和描述进行智能分类
    返回: (一级分类, 二级分类, 置信度)
    """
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
    
    # 默认：待分类
    return ("待分类", "待复核", 0.3)

def get_category_folder_name(cat1, cat2):
    """生成分类文件夹名"""
    cat1_index = list(CATEGORIES.keys()).index(cat1) + 1
    return f"{cat1_index:02d}-{cat1}/{cat2}"

def export_articles(days=90):
    """
    从Cubox数据库导出文章
    
    Args:
        days: 导出最近多少天的文章，默认90天（3个月）
    """
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Cubox数据库未找到: {DB_PATH}")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 计算时间范围
    cutoff_date = datetime.now() - timedelta(days=days)
    cutoff_ts = cutoff_date.timestamp() + 978307200  # Apple epoch转换
    
    cursor.execute("""
        SELECT 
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
    
    return results

def generate_markdown(article_data):
    """
    生成Markdown文件内容
    
    Args:
        article_data: (title, url, desc, wordcount, created_date)
    """
    title, url, desc, wordcount, created_date = article_data
    
    # 分类
    cat1, cat2, confidence = classify_article(title, desc, url)
    
    # 构建frontmatter
    status = "✓" if confidence >= 0.7 else "⚠️ 待复核"
    
    content = f"""---
title: {title}
url: {url}
category_1: {cat1}
category_2: {cat2}
confidence: {int(confidence * 100)}%
created_date: {created_date}
word_count: {wordcount or 0}
status: {status}
---

# {title}

**分类**: {cat1} / {cat2}  
**置信度**: {int(confidence * 100)}%  
**收藏时间**: {created_date}  
**原文链接**: [{url}]({url})

---

## 摘要

{desc or '暂无摘要'}

---

## 笔记

<!-- 在这里添加你的阅读笔记和思考 -->

"""
    return content, cat1, cat2, confidence

def main():
    """主函数"""
    log("=" * 60)
    log("Cubox全部文章自动化整理 - V4.0")
    log("=" * 60)
    
    # 统计
    stats = {
        "total": 0,
        "success": 0,
        "low_confidence": 0,
        "by_category": {}
    }
    
    try:
        # 1. 导出文章
        log("📥 正在从Cubox数据库导出文章...")
        articles = export_articles(days=90)
        stats["total"] = len(articles)
        log(f"✅ 导出完成: {len(articles)} 篇文章")
        
        # 2. 创建输出目录
        log("📁 创建输出目录...")
        for cat1 in CATEGORIES.keys():
            for cat2 in CATEGORIES[cat1]:
                folder_path = os.path.join(OUTPUT_BASE, get_category_folder_name(cat1, cat2))
                os.makedirs(folder_path, exist_ok=True)
        
        # 待复核目录
        os.makedirs(os.path.join(OUTPUT_BASE, "00-待复核"), exist_ok=True)
        log("✅ 目录创建完成")
        
        # 3. 处理每篇文章
        log("🔄 开始分类处理...")
        for i, article in enumerate(articles, 1):
            title, url, desc, wordcount, created_date = article
            
            # 生成Markdown
            content, cat1, cat2, confidence = generate_markdown(article)
            
            # 确定输出路径
            if confidence < 0.7:
                folder_path = os.path.join(OUTPUT_BASE, "00-待复核")
                stats["low_confidence"] += 1
            else:
                folder_path = os.path.join(OUTPUT_BASE, get_category_folder_name(cat1, cat2))
                stats["success"] += 1
            
            # 统计
            cat_key = f"{cat1}/{cat2}"
            stats["by_category"][cat_key] = stats["by_category"].get(cat_key, 0) + 1
            
            # 保存文件
            filename = f"{safe_filename(title)}.md"
            filepath = os.path.join(folder_path, filename)
            
            # 处理重名
            counter = 1
            while os.path.exists(filepath):
                filename = f"{safe_filename(title)}_{counter}.md"
                filepath = os.path.join(folder_path, filename)
                counter += 1
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 进度显示（每50篇）
            if i % 50 == 0:
                log(f"  进度: {i}/{len(articles)} ({i/len(articles)*100:.1f}%)")
        
        # 4. 生成分类统计报告
        log("📊 生成分类统计报告...")
        report_content = generate_report(stats)
        report_path = os.path.join(OUTPUT_BASE, "_分类统计报告.md")
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        # 5. 输出总结
        log("=" * 60)
        log("✅ 处理完成!")
        log(f"  总文章数: {stats['total']}")
        log(f"  成功分类: {stats['success']} ({stats['success']/stats['total']*100:.1f}%)")
        log(f"  待复核: {stats['low_confidence']} ({stats['low_confidence']/stats['total']*100:.1f}%)")
        log(f"  输出目录: {OUTPUT_BASE}")
        log(f"  统计报告: {report_path}")
        log("=" * 60)
        
    except Exception as e:
        log(f"❌ 错误: {str(e)}")
        raise

def generate_report(stats):
    """生成统计报告"""
    report = f"""# Cubox V4.0 分类统计报告

生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## 汇总数据

| 指标 | 数值 |
|------|------|
| 总文章数 | {stats['total']} |
| 成功分类 | {stats['success']} ({stats['success']/stats['total']*100:.1f}%) |
| 待复核 | {stats['low_confidence']} ({stats['low_confidence']/stats['total']*100:.1f}%) |

## 分类分布

| 分类 | 数量 | 占比 |
|------|------|------|
"""
    
    # 按数量排序
    sorted_categories = sorted(stats["by_category"].items(), key=lambda x: -x[1])
    for cat, count in sorted_categories[:30]:  # 只显示前30
        report += f"| {cat} | {count} | {count/stats['total']*100:.1f}% |\n"
    
    report += """
## 使用说明

1. **已分类文章**: 存放在对应分类文件夹中，可直接阅读
2. **待复核文章**: 存放在 `00-待复核/` 文件夹中，建议人工确认
3. **定期更新**: 可设置定时任务每周/每月自动运行

## 待复核文章处理建议

对于 `00-待复核/` 中的文章：
1. 阅读标题和摘要，判断真实主题
2. 手动移动到正确的分类文件夹
3. 或修改本文档的分类标签
"""
    
    return report

if __name__ == "__main__":
    main()
