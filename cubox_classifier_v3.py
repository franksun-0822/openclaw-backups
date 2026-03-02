#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 超精细化分类系统 V3.0 - 最终版
- 严格匹配规则
- 智能语义分析
- 精确到每个细类
"""

import sqlite3
import os
import re
import shutil
from datetime import datetime

CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"

# V3.0 分类规则 - 严格匹配
RULES_V3 = [
    # ===== AI技术（最高优先级）=====
    {'cat': 'AI技术/OpenClaw核心', 'keys': ['openclaw', 'clawdbot', 'clawhub', 'clawd'], 'weight': 30, 'must': ['claw']},
    {'cat': 'AI技术/AI编程', 'keys': ['cursor', 'trae', 'windsurf', 'vibe coding', 'ai编程', 'ai写代码'], 'weight': 25},
    {'cat': 'AI技术/扣子Coze', 'keys': ['coze', '扣子'], 'weight': 25},
    {'cat': 'AI技术/豆包即梦', 'keys': ['豆包', '即梦', 'seedance'], 'weight': 25},
    {'cat': 'AI技术/大模型应用', 'keys': ['gpt-4', 'gpt4', 'chatgpt', 'claude', 'kimi', '千问', 'qwen', 'llm', '大模型'], 'weight': 20},
    {'cat': 'AI技术/AI Agent', 'keys': ['ai agent', '智能体', 'multi-agent', 'agent团队'], 'weight': 20},
    {'cat': 'AI技术/Prompt工程', 'keys': ['prompt', '提示词', '提示工程'], 'weight': 18},
    {'cat': 'AI技术/RAG知识库', 'keys': ['rag', '检索增强', '向量数据库'], 'weight': 18},
    {'cat': 'AI技术/效率工具', 'keys': ['obsidian', 'notion', 'n8n', 'zapier'], 'weight': 15, 'exclude': ['claw']},
    
    # ===== 传统文化（高优先级）=====
    {'cat': '谋略智慧/孙子兵法', 'keys': ['孙子兵法', '孙武', '十三篇'], 'weight': 30, 'must': ['孙子']},
    {'cat': '谋略智慧/鬼谷子', 'keys': ['鬼谷子', '捭阖', '揣摩', '飞钳'], 'weight': 30, 'must': ['鬼谷子']},
    {'cat': '谋略智慧/毛选战略', 'keys': ['毛泽东选集', '毛选', '矛盾论', '实践论', '论持久战'], 'weight': 25, 'must': ['毛']},
    {'cat': '谋略智慧/三十六计', 'keys': ['三十六计', '走为上计', '声东击西'], 'weight': 25},
    {'cat': '谋略智慧/资治通鉴', 'keys': ['资治通鉴', '司马光'], 'weight': 25},
    {'cat': '谋略智慧/曾国藩', 'keys': ['曾国藩', '挺经', '冰鉴'], 'weight': 25},
    
    # ===== 投资创业（高优先级）=====
    {'cat': '商业投资/价值投资', 'keys': ['巴菲特', '价值投资', '芒格'], 'weight': 25},
    {'cat': '商业投资/股票投资', 'keys': ['股票', 'a股', '港股', '美股', '炒股', '选股'], 'weight': 20},
    {'cat': '商业投资/基金理财', 'keys': ['基金', 'etf', '定投', '指数基金'], 'weight': 20},
    {'cat': '商业投资/副业变现', 'keys': ['副业', '变现', '睡后收入', '被动收入'], 'weight': 20},
    {'cat': '商业投资/创业起步', 'keys': ['创业', 'startups', '从0到1', 'mvp'], 'weight': 20},
    {'cat': '商业投资/商业模式', 'keys': ['商业模式', '盈利模式'], 'weight': 18},
    {'cat': '商业投资/第二曲线', 'keys': ['第二曲线', '创新曲线'], 'weight': 18},
    
    # ===== 职场能力（中优先级）=====
    {'cat': '职场能力/向上管理', 'keys': ['向上管理', '管理老板'], 'weight': 20},
    {'cat': '职场能力/升职加薪', 'keys': ['升职加薪', '晋升', '升职'], 'weight': 20},
    {'cat': '职场能力/团队管理', 'keys': ['团队管理', '带团队', '领导力', '管人'], 'weight': 18},
    {'cat': '职场能力/团队协作', 'keys': ['团队协作', '跨部门协作', '协同'], 'weight': 15, 'exclude': ['管理']},
    {'cat': '职场能力/绩效管理', 'keys': ['绩效', 'kpi', 'okr'], 'weight': 18},
    {'cat': '职场能力/招聘面试', 'keys': ['招聘', '面试', '面试官'], 'weight': 18},
    {'cat': '职场能力/离职跳槽', 'keys': ['离职', '跳槽', '辞职'], 'weight': 18},
    
    # ===== 沟通表达（中优先级）=====
    {'cat': '沟通表达/演讲汇报', 'keys': ['演讲', '汇报', 'ppt', 'presentation'], 'weight': 20},
    {'cat': '沟通表达/写作表达', 'keys': ['写作', '文案', '公众号', '自媒体'], 'weight': 18},
    {'cat': '沟通表达/高情商沟通', 'keys': ['高情商', '沟通技巧', '好好说话'], 'weight': 18},
    {'cat': '沟通表达/谈判说服', 'keys': ['谈判', '说服', '影响力'], 'weight': 18},
    {'cat': '沟通表达/饭局应酬', 'keys': ['饭局', '应酬', '酒桌', '送礼'], 'weight': 18},
    {'cat': '沟通表达/人脉社交', 'keys': ['人脉', '社交', '圈子'], 'weight': 15},
    
    # ===== 思维认知（中优先级）=====
    {'cat': '思维认知/第一性原理', 'keys': ['第一性原理', '本质思考'], 'weight': 20},
    {'cat': '思维认知/系统思维', 'keys': ['系统思维', '系统思考', '系统动力学'], 'weight': 18},
    {'cat': '思维认知/概率思维', 'keys': ['概率思维', '贝叶斯', '期望值'], 'weight': 18},
    {'cat': '思维认知/二阶思维', 'keys': ['二阶思维', '二阶效应'], 'weight': 18},
    {'cat': '思维认知/批判性思维', 'keys': ['批判性思维', '独立思考'], 'weight': 18},
    {'cat': '思维认知/结构化思维', 'keys': ['结构化思维', 'mece', '金字塔原理'], 'weight': 15},
    
    # ===== 学习成长（中优先级）=====
    {'cat': '学习成长/高效学习', 'keys': ['高效学习', '学习方法', '费曼学习法'], 'weight': 18},
    {'cat': '学习成长/阅读方法', 'keys': ['阅读方法', '如何阅读', '读书笔记'], 'weight': 18},
    {'cat': '学习成长/知识管理', 'keys': ['知识管理', '第二大脑', '知识库'], 'weight': 18},
    {'cat': '学习成长/时间管理', 'keys': ['时间管理', 'gtd', '番茄工作法'], 'weight': 18},
    {'cat': '学习成长/习惯养成', 'keys': ['习惯', 'atomic habits', '微习惯'], 'weight': 18},
    
    # ===== 流程方法（中优先级）=====
    {'cat': '流程方法/SOP标准化', 'keys': ['sop', '标准作业程序', '标准化'], 'weight': 20},
    {'cat': '流程方法/流程优化', 'keys': ['流程优化', '流程再造', 'bpr'], 'weight': 18},
    {'cat': '流程方法/项目管理', 'keys': ['项目管理', '敏捷', 'scrum'], 'weight': 18},
    {'cat': '流程方法/复盘总结', 'keys': ['复盘', '总结', '事后分析'], 'weight': 18},
    {'cat': '流程方法/闭环管理', 'keys': ['闭环', 'pdca'], 'weight': 18},
]

def classify_v3(title, desc, url):
    """V3分类 - 严格匹配"""
    text = f"{title} {desc or ''} {url or ''}".lower()
    
    best_cat = None
    best_score = 0
    
    for rule in RULES_V3:
        score = 0
        
        # 关键词匹配
        for key in rule['keys']:
            if key.lower() in text:
                score += rule['weight']
        
        # 必须词检查
        must = rule.get('must', [])
        if must and not any(m.lower() in text for m in must):
            score = 0
        
        # 排除词检查
        exclude = rule.get('exclude', [])
        for ex in exclude:
            if ex.lower() in text:
                score -= 50
        
        if score > best_score:
            best_score = score
            best_cat = rule['cat']
    
    # 严格阈值
    if best_score >= 15:
        return best_cat, best_score, 'precise'
    
    # Fallback - 基于语义
    return semantic_fallback(title, desc), 5, 'semantic'

def semantic_fallback(title, desc):
    """语义Fallback - 智能分配"""
    text = (title + " " + (desc or "")).lower()
    
    # 技术类
    if any(k in text for k in ['ollama', '本地部署', '私有化']):
        return 'AI技术/大模型应用'
    if any(k in text for k in ['win10', 'win11', 'windows', 'macos', 'linux']):
        return 'AI技术/效率工具'
    if any(k in text for k in ['nas', '飞牛', '群晖', 'synology']):
        return 'AI技术/效率工具'
    if any(k in text for k in ['cloudflare', '内网穿透', '远程访问']):
        return 'AI技术/效率工具'
    if any(k in text for k in ['内控', '审计', '风控', '合规']):
        return '流程方法/SOP标准化'
    
    # 组织管理类
    if any(k in text for k in ['组织架构', '事业部', '分权', '集权']):
        return '职场能力/团队管理'
    if any(k in text for k in ['供应链', '采购', '供应商']):
        return '流程方法/项目管理'
    
    # 思维类
    if any(k in text for k in ['销售思维', '思维模型', '30个思维']):
        return '思维认知/结构化思维'
    if any(k in text for k in ['战略思维', '流量思维']):
        return '思维认知/系统思维'
    if any(k in text for k in ['破局', '黄金十年', '人生关键词']):
        return '学习成长/高效学习'
    if any(k in text for k in ['认知觉醒', '认识自己']):
        return '学习成长/知识管理'
    
    # 默认
    if any(k in text for k in ['思维', '模型', '框架']):
        return '思维认知/结构化思维'
    if any(k in text for k in ['如何', '怎么', '方法', '技巧']):
        return '学习成长/高效学习'
    
    return '学习成长/知识管理'

def create_md_v3(title, url, desc, cat, date, score, method):
    """创建Markdown V3"""
    try:
        ts = date - 978307200
        date_str = datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
    except:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    return f"""---
title: {title}
date: {date_str}
category: {cat}
source: Cubox
classifier: v3.0
match_score: {score}
match_method: {method}
---

# {title}

**链接**: [{url}]({url})

**分类**: {cat}

**匹配得分**: {score} ({method})

---

## 核心概念
（待提取：一句话定义）

## 关键要点
1. 
2. 
3. 

## 系统思考
- 输入: 
- 过程: 
- 输出: 
- 反馈: 

## 行动项
- [ ] 

## 原文摘要
{desc or "暂无"}

---
_分类: {cat}_
_得分: {score}_
_方法: {method}_
"""

def main():
    print("🚀 Cubox超精细化分类 V3.0")
    print("="*60)
    
    # 清理旧数据
    old = os.path.join(VAULT_PATH, "Cubox智能分类V2")
    if os.path.exists(old):
        print("🗑️  清理旧数据...")
        shutil.rmtree(old)
    
    # 连接数据库
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE FROM ZBOOKMARK ORDER BY ZCREATEDATE DESC")
    articles = cursor.fetchall()
    conn.close()
    
    print(f"📚 总文章: {len(articles)}")
    
    stats = {}
    methods = {'precise': 0, 'semantic': 0}
    
    for idx, (title, url, desc, date) in enumerate(articles, 1):
        if not title or not url:
            continue
        
        cat, score, method = classify_v3(title, desc or "", url)
        methods[method] += 1
        stats[cat] = stats.get(cat, 0) + 1
        
        # 创建文件
        folder = os.path.join(VAULT_PATH, "Cubox智能分类V3", cat)
        os.makedirs(folder, exist_ok=True)
        
        fname = re.sub(r'[\\/*?:"<>|]', '', title)[:100] + ".md"
        fpath = os.path.join(folder, fname)
        
        # 处理重复
        c = 1
        while os.path.exists(fpath):
            fpath = os.path.join(folder, re.sub(r'[\\/*?:"<>|]', '', title)[:100] + f"_{c}.md")
            c += 1
        
        # 写入
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(create_md_v3(title, url, desc, cat, date, score, method))
        
        if idx % 500 == 0:
            print(f"  ✅ {idx}/{len(articles)}...")
    
    # 统计
    print("\n" + "="*60)
    print("分类统计（前25）:")
    for cat, cnt in sorted(stats.items(), key=lambda x: -x[1])[:25]:
        print(f"  {cat}: {cnt}篇")
    
    print(f"\n匹配方法:")
    print(f"  精确匹配: {methods['precise']}篇")
    print(f"  语义匹配: {methods['semantic']}篇")
    
    print(f"\n📂 位置: {VAULT_PATH}/Cubox智能分类V3/")
    print(f"📊 共{len(stats)}个分类")

if __name__ == "__main__":
    main()
