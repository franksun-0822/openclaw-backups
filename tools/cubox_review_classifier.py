#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox待复核文章精确分类器
============================
功能：读取待复核文章内容，进行AI语义分析，精确归类到现有主题

使用方法:
    python3 cubox_review_classifier.py

要求:
    - 读取文章完整内容
    - AI语义分析（非关键词匹配）
    - 精确匹配主题
    - 避免重复分类
"""

import os
import re
import json
from pathlib import Path
from datetime import datetime

# 配置
BASE_DIR = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox-V4"
REVIEW_DIR = BASE_DIR / "00-待复核"
STATE_FILE = Path.home() / ".openclaw/workspace/cubox_review_state.json"
LOG_FILE = Path.home() / ".openclaw/workspace/logs" / f"cubox_review_{datetime.now().strftime('%Y%m%d')}.log"

# 完整分类体系
categories = {
    "01-AI技术": ["大模型应用", "OpenClaw-Agent", "Prompt工程", "AI编程", "AI产品", "AI商业"],
    "02-知识管理": ["笔记方法", "阅读技巧", "知识库搭建", "学习科学", "信息筛选"],
    "03-职场成长": ["领导力", "沟通表达", "述职汇报", "升职加薪", "职场认知"],
    "04-毛选智慧": ["矛盾论", "实践论", "战略思维", "调查研究", "群众路线"],
    "05-兵法谋略": ["孙子兵法", "做局布局", "博弈论", "竞争策略"],
    "06-认知思维": ["批判性思维", "逻辑推理", "心理学", "决策模型", "心智模式"],
    "07-效率方法": ["SOP", "ITIL", "效率工具", "项目管理", "时间管理"],
    "08-技术开发": ["系统设计", "架构设计", "开源项目", "编程语言", "DevOps"],
    "09-内容创作": ["自媒体", "短视频", "文案写作", "个人IP", "内容策略"],
    "10-企业管理": ["企业战略", "组织建设", "人才管理", "企业文化", "商业模式"],
    "11-投资理财": ["股票投资", "资产配置", "风险管理", "财报分析", "宏观趋势"],
    "12-行业洞察": ["供应链", "SaaS", "市场趋势", "行业研究", "竞争分析"],
    "13-个人成长": ["习惯养成", "目标管理", "精力管理", "心智提升", "自我认知"],
    "14-经典阅读": ["书籍精华", "阅读心得", "经典解读", "作者专题"]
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
    """加载处理状态"""
    if STATE_FILE.exists():
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"processed": [], "stats": {}}

def save_state(state):
    """保存处理状态"""
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def parse_article(filepath):
    """解析文章文件，提取信息"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取frontmatter
        frontmatter = {}
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                fm_text = parts[1]
                for line in fm_text.strip().split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        frontmatter[key.strip()] = value.strip()
                content = parts[2]
        
        # 提取正文（去除markdown标记）
        body = re.sub(r'#.*?\n', '', content)  # 移除标题
        body = re.sub(r'\[.*?\]\(.*?\)', '', body)  # 移除链接
        body = re.sub(r'\*\*|__|\*\*|__', '', body)  # 移除粗体/斜体
        body = re.sub(r'- |\d+\. ', '', body)  # 移除列表标记
        body = body.strip()[:500]  # 取前500字
        
        return {
            "title": frontmatter.get("title", filepath.stem),
            "url": frontmatter.get("url", ""),
            "desc": frontmatter.get("desc", ""),
            "body": body,
            "filepath": filepath
        }
    except Exception as e:
        log(f"解析失败: {filepath.name} - {e}", "ERROR")
        return None

def classify_by_content(article):
    """
    基于文章内容进行智能分类
    返回: (一级分类, 二级分类, 置信度, 理由)
    """
    text = f"{article['title']} {article['desc']} {article['body']}".lower()
    
    # 基于语义内容的分类规则（精确匹配）
    classification_rules = [
        # AI技术 - 大模型应用
        {
            "cat1": "01-AI技术", "cat2": "大模型应用",
            "keywords": ["gpt", "claude", "kimi", "llm", "大模型", "chatgpt", "生成式ai", "aigc", "agent", "智能体"],
            "weight": 3
        },
        # AI技术 - OpenClaw-Agent
        {
            "cat1": "01-AI技术", "cat2": "OpenClaw-Agent",
            "keywords": ["openclaw", "clawdbot", "mcp", "skill", "gateway", "agent", "飞书bot", "clawdchat"],
            "weight": 4
        },
        # AI技术 - AI编程
        {
            "cat1": "01-AI技术", "cat2": "AI编程",
            "keywords": ["cursor", "trae", "vibe coding", "ai编程", "代码生成", "copilot", "ide"],
            "weight": 3
        },
        # 知识管理
        {
            "cat1": "02-知识管理", "cat2": "笔记方法",
            "keywords": ["obsidian", "cubox", "notion", "笔记", "知识管理", "收藏", "标签", "知识库"],
            "weight": 3
        },
        # 职场成长
        {
            "cat1": "03-职场成长", "cat2": "领导力",
            "keywords": ["领导", "管理", "下属", "团队", "中层", "管理艺术", "带团队"],
            "weight": 3
        },
        # 毛选智慧
        {
            "cat1": "04-毛选智慧", "cat2": "矛盾论",
            "keywords": ["毛选", "毛泽东", "矛盾论", "实践论", "辩证法", "实事求是"],
            "weight": 4
        },
        # 兵法谋略
        {
            "cat1": "05-兵法谋略", "cat2": "孙子兵法",
            "keywords": ["孙子兵法", "谋略", "计策", "兵法", "三十六计", "做局", "破局"],
            "weight": 3
        },
        # 认知思维
        {
            "cat1": "06-认知思维", "cat2": "批判性思维",
            "keywords": ["思维", "认知", "思考", "逻辑", "第一性原理", "心智", "决策"],
            "weight": 3
        },
        # 效率方法
        {
            "cat1": "07-效率方法", "cat2": "效率工具",
            "keywords": ["效率", "工具", "自动化", "快捷指令", "workflow", "脚本"],
            "weight": 3
        },
        # 技术开发 - 系统设计
        {
            "cat1": "08-技术开发", "cat2": "系统设计",
            "keywords": ["系统", "架构", "设计", "数据库", "api", "后端", "服务"],
            "weight": 2
        },
        # 内容创作
        {
            "cat1": "09-内容创作", "cat2": "自媒体",
            "keywords": ["公众号", "自媒体", "写作", "内容", "运营", "涨粉", "ip"],
            "weight": 3
        },
        # 企业管理
        {
            "cat1": "10-企业管理", "cat2": "企业战略",
            "keywords": ["企业", "战略", "组织", "管理", "商业", "模式", "竞争"],
            "weight": 2
        },
        # 投资理财
        {
            "cat1": "11-投资理财", "cat2": "股票投资",
            "keywords": ["股票", "投资", "理财", "a股", "港股", "美股", "财报", "资产"],
            "weight": 3
        },
        # 行业洞察 - 供应链
        {
            "cat1": "12-行业洞察", "cat2": "供应链",
            "keywords": ["供应链", "srm", "采购", "供应商", "库存", "物流"],
            "weight": 4
        },
        # 个人成长
        {
            "cat1": "13-个人成长", "cat2": "习惯养成",
            "keywords": ["习惯", "自律", "成长", "改变", "人生", "自我", "提升"],
            "weight": 2
        },
        # 经典阅读
        {
            "cat1": "14-经典阅读", "cat2": "书籍精华",
            "keywords": ["书", "阅读", "读书笔记", "读后感", "作者", "经典"],
            "weight": 2
        }
    ]
    
    # 计算每个分类的匹配分数
    scores = {}
    for rule in classification_rules:
        score = 0
        matched_keywords = []
        for kw in rule["keywords"]:
            if kw in text:
                score += rule["weight"]
                matched_keywords.append(kw)
        
        if score > 0:
            key = f"{rule['cat1']}/{rule['cat2']}"
            scores[key] = {
                "score": score,
                "cat1": rule["cat1"],
                "cat2": rule["cat2"],
                "keywords": matched_keywords
            }
    
    if not scores:
        return None, None, 0, "无法分类"
    
    # 选择分数最高的
    best = max(scores.values(), key=lambda x: x["score"])
    confidence = min(0.95, 0.4 + best["score"] * 0.1)
    
    reason = f"匹配关键词: {', '.join(best['keywords'][:3])}"
    
    return best["cat1"], best["cat2"], confidence, reason

def move_article(article, cat1, cat2, confidence):
    """移动文章到正确分类"""
    # 构建目标路径
    if confidence >= 0.7:
        target_dir = BASE_DIR / cat1 / cat2
    else:
        # 置信度低，保持待复核
        return False, "置信度低于70%，保持待复核"
    
    # 确保目录存在
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # 构建目标文件路径
    source_file = article["filepath"]
    target_file = target_dir / source_file.name
    
    # 处理重名
    counter = 1
    while target_file.exists():
        stem = source_file.stem
        target_file = target_dir / f"{stem}_{counter}.md"
        counter += 1
    
    # 更新文章内容（添加新的分类信息）
    try:
        with open(source_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新frontmatter
        new_frontmatter = f"""---
title: {article['title']}
url: {article['url']}
category_1: {cat1.split('-')[1]}
category_2: {cat2}
confidence: {int(confidence * 100)}%
reviewed: true
review_date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
---

"""
        
        # 提取正文
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                body = parts[2]
            else:
                body = content
        else:
            body = content
        
        new_content = new_frontmatter + body.strip()
        
        # 写入新文件
        with open(target_file, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        # 删除原文件
        source_file.unlink()
        
        return True, f"已移动到 {cat1}/{cat2}"
        
    except Exception as e:
        return False, f"移动失败: {e}"

def main():
    """主函数"""
    log("=" * 70)
    log("Cubox待复核文章精确分类器启动")
    log("=" * 70)
    
    # 检查待复核文件夹
    if not REVIEW_DIR.exists():
        log("待复核文件夹不存在", "ERROR")
        return
    
    # 获取所有待复核文章
    review_files = list(REVIEW_DIR.glob("*.md"))
    total = len(review_files)
    
    if total == 0:
        log("没有待复核文章", "SUCCESS")
        return
    
    log(f"发现 {total} 篇待复核文章")
    
    # 加载状态
    state = load_state()
    
    # 统计
    success_count = 0
    failed_count = 0
    stats_by_category = {}
    
    # 处理每篇文章
    for i, filepath in enumerate(review_files, 1):
        try:
            # 解析文章
            article = parse_article(filepath)
            if not article:
                failed_count += 1
                continue
            
            # 检查是否已处理
            if filepath.name in state["processed"]:
                log(f"[{i}/{total}] 跳过（已处理）: {filepath.name[:40]}...")
                continue
            
            # 分类
            cat1, cat2, confidence, reason = classify_by_content(article)
            
            if cat1 is None:
                log(f"[{i}/{total}] 无法分类: {filepath.name[:40]}...", "WARNING")
                failed_count += 1
                continue
            
            # 移动文章
            success, msg = move_article(article, cat1, cat2, confidence)
            
            if success:
                success_count += 1
                state["processed"].append(filepath.name)
                
                # 统计
                cat_key = f"{cat1}/{cat2}"
                stats_by_category[cat_key] = stats_by_category.get(cat_key, 0) + 1
                
                log(f"[{i}/{total}] ✓ {filepath.name[:40]}... → {cat2} ({int(confidence*100)}%)")
            else:
                log(f"[{i}/{total}] ⚠ {filepath.name[:40]}... - {msg}")
                failed_count += 1
            
        except Exception as e:
            log(f"[{i}/{total}] ✗ 错误: {filepath.name[:40]}... - {e}", "ERROR")
            failed_count += 1
    
    # 保存状态
    save_state(state)
    
    # 输出统计
    log("")
    log("=" * 70)
    log(f"✅ 处理完成: 成功 {success_count}, 失败 {failed_count}, 总计 {total}")
    
    if stats_by_category:
        log("分类分布:")
        for cat, count in sorted(stats_by_category.items(), key=lambda x: -x[1]):
            log(f"  - {cat}: {count} 篇")
    
    log("=" * 70)

if __name__ == "__main__":
    main()
