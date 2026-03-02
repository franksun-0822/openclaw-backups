#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 超精细化分类系统 V3.1 (Final)
- 修复所有分类准确性问题
- 更严格的匹配规则
- 智能语义分析优化
"""

import sqlite3
import os
import re
import shutil
from datetime import datetime

# ==================== 配置 ====================
CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"

# ==================== 分类规则 V3.1 ====================
# 格式: (分类名, 关键词列表, 权重, 必须词列表, 排除词列表)

CLASSIFICATION_RULES = [
    # ===== AI技术（最高优先级）=====
    ('AI技术/OpenClaw', ['openclaw', 'clawdbot', 'clawhub', 'clawd', 'gateway', 'skill', 'mcp'], 30, ['claw'], []),
    ('AI技术/Cursor编程', ['cursor', 'trae', 'windsurf', 'vibe coding', 'ai编程', 'ai写代码'], 28, [], []),
    ('AI技术/Coze智能体', ['coze', '扣子', '豆包智能体'], 28, [], []),
    ('AI技术/大模型应用', ['gpt-4', 'gpt4', 'chatgpt', 'claude', 'kimi', '千问', 'qwen', 'llm', '大模型'], 25, [], ['openclaw']),
    ('AI技术/AI Agent', ['ai agent', '智能体', 'multi-agent', 'agent团队'], 25, [], ['coze', '扣子']),
    ('AI技术/Prompt工程', ['prompt', '提示词', '提示工程'], 22, [], []),
    ('AI技术/RAG知识库', ['rag', '检索增强', '向量数据库', 'embedding'], 22, [], []),
    ('AI技术/效率工具', ['obsidian', 'notion', 'n8n', 'zapier', '飞书多维表格'], 20, [], ['claw']),
    ('AI技术/豆包即梦', ['豆包', '即梦', 'seedance', '火山引擎'], 20, [], ['coze']),
    
    # ===== 传统文化谋略（高优先级）=====
    ('谋略智慧/孙子兵法', ['孙子兵法', '孙武', '十三篇', '知己知彼'], 30, ['孙子'], []),
    ('谋略智慧/鬼谷子', ['鬼谷子', '捭阖', '揣摩', '飞钳', '纵横术'], 30, ['鬼谷子'], []),
    ('谋略智慧/毛选战略', ['毛泽东选集', '毛选', '矛盾论', '实践论', '论持久战', '毛泽东'], 28, ['毛'], []),
    ('谋略智慧/三十六计', ['三十六计', '走为上计', '声东击西', '围魏救赵'], 25, [], []),
    ('谋略智慧/资治通鉴', ['资治通鉴', '司马光', '帝王术'], 25, [], []),
    ('谋略智慧/曾国藩', ['曾国藩', '曾文正公', '挺经', '冰鉴'], 25, [], []),
    ('谋略智慧/职场权谋', ['职场政治', '办公室政治', '站队', '派系', '权谋'], 22, [], []),
    ('谋略智慧/城府心机', ['城府', '心机', '城府深'], 22, [], []),
    
    # ===== 商业投资（高优先级）=====
    ('商业投资/价值投资', ['巴菲特', '价值投资', '芒格', '护城河'], 28, [], []),
    ('商业投资/股票投资', ['股票', 'a股', '港股', '美股', '炒股', '选股'], 25, [], ['巴菲特']),
    ('商业投资/基金理财', ['基金', 'etf', '定投', '指数基金', '基金经理'], 25, [], []),
    ('商业投资/副业变现', ['副业', '变现', '睡后收入', '被动收入', '斜杠'], 25, [], []),
    ('商业投资/创业起步', ['创业', '从0到1', 'mvp', '冷启动'], 25, [], ['副业']),
    ('商业投资/商业模式', ['商业模式', '盈利模式', '商业画布'], 22, [], []),
    ('商业投资/第二曲线', ['第二曲线', '创新曲线', '转型'], 22, [], []),
    ('商业投资/财富自由', ['财富自由', '财务自由', 'fire运动'], 22, [], []),
    
    # ===== 职场能力（中优先级）=====
    ('职场能力/向上管理', ['向上管理', '管理老板', '汇报工作'], 25, [], []),
    ('职场能力/升职加薪', ['升职加薪', '晋升', '升职', '加薪谈判'], 25, [], []),
    ('职场能力/团队管理', ['团队管理', '带团队', '领导力', '管人'], 25, [], []),
    ('职场能力/团队协作', ['团队协作', '跨部门协作', '协同'], 20, ['管理'], []),
    ('职场能力/绩效管理', ['绩效', 'kpi', 'okr', '绩效考核'], 22, [], []),
    ('职场能力/招聘面试', ['招聘', '面试', '面试官', '招人'], 22, [], []),
    ('职场能力/培训发展', ['培训', '人才发展', '梯队', '继任'], 22, [], []),
    ('职场能力/离职跳槽', ['离职', '跳槽', '辞职', '换工作', '裸辞'], 22, [], []),
    
    # ===== 沟通表达（中优先级）=====
    ('沟通表达/演讲汇报', ['演讲', '汇报', 'ppt', 'presentation'], 25, [], []),
    ('沟通表达/写作表达', ['写作', '文案', '公众号', '自媒体'], 23, [], []),
    ('沟通表达/高情商沟通', ['高情商', '沟通技巧', '好好说话', '会说话'], 22, [], []),
    ('沟通表达/谈判说服', ['谈判', '说服', '影响力'], 22, [], []),
    ('沟通表达/饭局应酬', ['饭局', '应酬', '酒桌', '送礼'], 22, [], []),
    ('沟通表达/人脉社交', ['人脉', '社交', '圈子', '关系'], 20, [], []),
    ('沟通表达/非暴力沟通', ['非暴力沟通', 'nvc', '同理心'], 22, [], []),
    ('沟通表达/冲突处理', ['冲突', '矛盾', '化解', '调解'], 22, [], []),
    
    # ===== 思维认知（中优先级）=====
    ('思维认知/第一性原理', ['第一性原理', '本质思考', '根因'], 25, [], []),
    ('思维认知/系统思维', ['系统思维', '系统思考', '系统动力学', '反馈回路'], 23, [], []),
    ('思维认知/结构化思维', ['结构化思维', 'mece', '金字塔原理', '框架'], 22, [], []),
    ('思维认知/批判性思维', ['批判性思维', '独立思考', '逻辑谬误'], 22, [], []),
    ('思维认知/概率思维', ['概率思维', '贝叶斯', '期望值', '费马帕斯卡'], 22, [], []),
    ('思维认知/二阶思维', ['二阶思维', '二阶效应', '连锁反应'], 22, [], []),
    ('思维认知/灰度思维', ['灰度思维', '灰度决策'], 22, [], []),
    ('思维认知/反事实思维', ['反事实', '虚拟历史', '如果当初'], 20, [], []),
    
    # ===== 学习成长（中优先级）=====
    ('学习成长/高效学习', ['高效学习', '学习方法', '学习技巧', '费曼学习法'], 22, [], []),
    ('学习成长/刻意练习', ['刻意练习', '一万小时', '刻意训练'], 22, [], []),
    ('学习成长/阅读方法', ['阅读方法', '如何阅读', '读书笔记', '速读'], 22, [], []),
    ('学习成长/知识管理', ['知识管理', '第二大脑', '知识库', '笔记系统'], 22, [], []),
    ('学习成长/时间管理', ['时间管理', 'gtd', '番茄工作法', '精力管理'], 22, [], []),
    ('学习成长/习惯养成', ['习惯', 'atomic habits', '微习惯', '养成'], 22, [], []),
    ('学习成长/外语学习', ['英语', '雅思', '托福', '口语', '背单词'], 22, [], []),
    ('学习成长/考证考试', ['考证', '备考', '资格', '证书', 'pmp'], 22, [], []),
    
    # ===== 流程方法（中优先级）=====
    ('流程方法/SOP标准化', ['sop', '标准作业程序', '标准化', '操作手册'], 25, [], []),
    ('流程方法/流程优化', ['流程优化', '流程再造', 'bpr', '精益'], 23, [], []),
    ('流程方法/闭环管理', ['闭环', 'pdca', '闭环思维'], 22, [], []),
    ('流程方法/项目管理', ['项目管理', '敏捷', 'scrum', '看板'], 22, [], []),
    ('流程方法/数据分析', ['数据分析', '数据驱动', '数据分析师', 'sql', 'python数据分析'], 22, [], []),
    ('流程方法/复盘总结', ['复盘', '总结', '事后分析'], 22, [], []),
    ('流程方法/战略解码', ['战略解码', '战略落地', '战略执行'], 22, [], []),
    ('流程方法/组织设计', ['组织设计', '组织架构', '组织发展', 'od'], 22, [], []),
]

# ==================== 函数 ====================

def calculate_score(text, rule):
    """计算分类得分"""
    cat, keys, weight, must, exclude = rule
    text_lower = text.lower()
    score = 0
    
    # 关键词匹配
    for key in keys:
        if key.lower() in text_lower:
            score += weight
    
    # 必须词检查
    if must and not any(m.lower() in text_lower for m in must):
        return 0, cat
    
    # 排除词检查
    if exclude:
        for ex in exclude:
            if ex.lower() in text_lower:
                score -= 40
    
    return score, cat

def smart_classify(title, desc, url):
    """智能分类"""
    text = f"{title} {desc or ''} {url or ''}"
    
    best_cat = None
    best_score = 0
    
    # 精确匹配
    for rule in CLASSIFICATION_RULES:
        score, cat = calculate_score(text, rule)
        if score > best_score:
            best_score = score
            best_cat = cat
    
    # 严格阈值
    if best_score >= 15:
        return best_cat, best_score, 'precise'
    
    # 语义Fallback
    return semantic_fallback(title, desc), 5, 'semantic'

def semantic_fallback(title, desc):
    """语义Fallback"""
    text = (title + " " + (desc or "")).lower()
    
    # 技术类
    if 'cursor' in text or 'trae' in text or ('ai' in text and '编程' in text):
        return 'AI技术/Cursor编程'
    if 'coze' in text or '扣子' in text:
        return 'AI技术/Coze智能体'
    if 'openclaw' in text or 'clawdbot' in text or 'clawd' in text:
        return 'AI技术/OpenClaw'
    if '豆包' in text or '即梦' in text:
        return 'AI技术/豆包即梦'
    if any(k in text for k in ['gpt', 'claude', 'llm', '大模型']):
        return 'AI技术/大模型应用'
    if 'obsidian' in text or 'notion' in text or 'n8n' in text:
        return 'AI技术/效率工具'
    
    # 谋略类
    if '孙子' in text or '兵法' in text:
        return '谋略智慧/孙子兵法'
    if '鬼谷子' in text:
        return '谋略智慧/鬼谷子'
    if '毛选' in text or '毛泽东' in text or '矛盾论' in text:
        return '谋略智慧/毛选战略'
    
    # 投资类
    if '巴菲特' in text:
        return '商业投资/价值投资'
    if '股票' in text or '炒股' in text:
        return '商业投资/股票投资'
    if '副业' in text:
        return '商业投资/副业变现'
    if '创业' in text:
        return '商业投资/创业起步'
    
    # 职场类
    if '向上管理' in text:
        return '职场能力/向上管理'
    if '升职' in text or '加薪' in text:
        return '职场能力/升职加薪'
    if '团队管理' in text or '领导力' in text:
        return '职场能力/团队管理'
    
    # 沟通类
    if '演讲' in text or '汇报' in text or 'ppt' in text:
        return '沟通表达/演讲汇报'
    if '写作' in text or '文案' in text:
        return '沟通表达/写作表达'
    if '沟通' in text:
        return '沟通表达/高情商沟通'
    
    # 流程类
    if 'sop' in text or '标准化' in text:
        return '流程方法/SOP标准化'
    if '流程' in text and '优化' in text:
        return '流程方法/流程优化'
    if '项目' in text:
        return '流程方法/项目管理'
    if '复盘' in text:
        return '流程方法/复盘总结'
    
    # 学习类
    if '阅读' in text or '读书' in text:
        return '学习成长/阅读方法'
    if '知识管理' in text or '第二大脑' in text:
        return '学习成长/知识管理'
    if '时间管理' in text or 'gtd' in text:
        return '学习成长/时间管理'
    
    # 思维类
    if '第一性原理' in text:
        return '思维认知/第一性原理'
    if '系统思维' in text:
        return '思维认知/系统思维'
    
    # 默认
    return '学习成长/高效学习'

def create_markdown(title, url, desc, category, date, score, method):
    """创建Markdown"""
    try:
        ts = date - 978307200
        date_str = datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
    except:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    return f"""---
title: {title}
date: {date_str}
category: {category}
source: Cubox
classifier: v3.1
match_score: {score}
match_method: {method}
---

# {title}

**链接**: [{url}]({url})  
**分类**: {category}  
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
_分类: {category}_
_得分: {score}_
_方法: {method}_
_处理: {datetime.now().strftime("%Y-%m-%d %H:%M")}_
"""

def main():
    """主函数"""
    print("🚀 Cubox超精细化分类 V3.1")
    print("="*60)
    
    # 清理旧数据
    old = os.path.join(VAULT_PATH, "Cubox智能分类V3")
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
    print("="*60)
    
    stats = {}
    methods = {'precise': 0, 'semantic': 0}
    processed = 0
    errors = 0
    
    for idx, (title, url, desc, date) in enumerate(articles, 1):
        if not title or not url:
            errors += 1
            continue
        
        category, score, method = smart_classify(title, desc or "", url)
        methods[method] += 1
        stats[category] = stats.get(category, 0) + 1
        
        # 创建文件夹
        folder = os.path.join(VAULT_PATH, "Cubox智能分类V3.1", category)
        os.makedirs(folder, exist_ok=True)
        
        # 文件名
        fname = re.sub(r'[\\/*?:"<>|]', '', title)[:100] + ".md"
        fpath = os.path.join(folder, fname)
        
        # 处理重复
        c = 1
        while os.path.exists(fpath):
            fpath = os.path.join(folder, re.sub(r'[\\/*?:"<>|]', '', title)[:100] + f"_{c}.md")
            c += 1
        
        # 写入
        try:
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(create_markdown(title, url, desc, category, date, score, method))
            processed += 1
            
            if processed % 500 == 0:
                print(f"  ✅ {processed}/{len(articles)}...")
        except Exception as e:
            errors += 1
    
    # 统计
    print("\n" + "="*60)
    print(f"✅ 完成!")
    print(f"   总文章: {len(articles)}")
    print(f"   成功: {processed}")
    print(f"   错误: {errors}")
    print("="*60)
    
    print("\n📊 分类统计（前20）:")
    for cat, cnt in sorted(stats.items(), key=lambda x: -x[1])[:20]:
        print(f"  {cat}: {cnt}篇")
    
    print(f"\n📈 匹配方法:")
    print(f"  精确: {methods['precise']}篇 ({methods['precise']/processed*100:.1f}%)")
    print(f"  语义: {methods['semantic']}篇 ({methods['semantic']/processed*100:.1f}%)")
    
    print(f"\n📂 位置: {VAULT_PATH}/Cubox智能分类V3.1/")
    print(f"📊 共{len(stats)}个分类")

if __name__ == "__main__":
    main()
