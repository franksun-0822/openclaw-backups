#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 超精细化分类系统 V2.0
- 二级分类体系（大类+细类）
- 更严格的匹配规则
- 置信度评分机制
- 人工复核标记
"""

import sqlite3
import os
import re
import json
import hashlib
from datetime import datetime

CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
SYNC_LOG_V2 = os.path.expanduser("~/.openclaw/workspace/cubox_sync_v2.json")

# ==================== 超精细化分类体系 ====================
# 一级分类：8大领域
# 二级分类：72个细类

CLASSIFICATION_V2 = {
    # ===== 领域1：AI技术与工具 =====
    'AI技术': {
        'OpenClaw核心': {
            'keywords': ['openclaw', 'clawdbot', 'gateway', 'skill', 'mcp'],
            'must_have': ['claw'],
            'score_threshold': 15
        },
        'AI Agent开发': {
            'keywords': ['ai agent', '智能体', 'multi-agent', 'agent团队', 'autogpt'],
            'exclude': ['openclaw'],
            'score_threshold': 12
        },
        '大模型应用': {
            'keywords': ['gpt-4', 'gpt4', 'claude', 'kimi', 'qwen', 'llm', '大模型'],
            'exclude': ['openclaw', 'agent'],
            'score_threshold': 10
        },
        'Prompt工程': {
            'keywords': ['prompt', '提示词', '提示工程', '上下文工程'],
            'score_threshold': 12
        },
        'RAG知识库': {
            'keywords': ['rag', '知识库', '向量数据库', 'embedding', '检索增强'],
            'score_threshold': 12
        },
        'AI编程工具': {
            'keywords': ['cursor', 'trae', 'windsurf', 'claude code', 'vibe coding', 'ai编程', 'ai写代码'],
            'score_threshold': 12
        },
        '扣子Coze': {
            'keywords': ['coze', '扣子', '字节智能体'],
            'score_threshold': 10
        },
        '豆包即梦': {
            'keywords': ['豆包', '即梦', 'seedance', '火山引擎'],
            'score_threshold': 10
        },
        '效率工具': {
            'keywords': ['obsidian', 'notion', 'n8n', 'zapier', '自动化工具'],
            'exclude': ['openclaw'],
            'score_threshold': 10
        },
    },
    
    # ===== 领域2：思维认知 =====
    '思维认知': {
        '系统思维': {
            'keywords': ['系统思维', '系统思考', '系统动力学', '反馈回路', '增强回路'],
            'score_threshold': 12
        },
        '第一性原理': {
            'keywords': ['第一性原理', '第一原理', '本质思考', '底层逻辑'],
            'score_threshold': 12
        },
        '结构化思维': {
            'keywords': ['结构化思维', 'mece', '金字塔原理', '框架思维', '体系化'],
            'score_threshold': 10
        },
        '批判性思维': {
            'keywords': ['批判性思维', '独立思考', '逻辑谬误', '证伪'],
            'score_threshold': 10
        },
        '概率思维': {
            'keywords': ['概率思维', '贝叶斯', '期望值', '决策树', '费马帕斯卡'],
            'score_threshold': 10
        },
        '二阶思维': {
            'keywords': ['二阶思维', '二阶效应', '连锁反应', ' unintended consequences'],
            'score_threshold': 10
        },
        '灰度思维': {
            'keywords': ['灰度思维', '灰度决策', '非黑即白', '模糊决策'],
            'score_threshold': 10
        },
        '反事实思维': {
            'keywords': ['反事实', '虚拟历史', '如果当初', '假设思维'],
            'score_threshold': 8
        },
    },
    
    # ===== 领域3：传统文化谋略 =====
    '谋略智慧': {
        '孙子兵法': {
            'keywords': ['孙子兵法', '孙武', '十三篇', '知己知彼', '百战不殆'],
            'must_have': ['孙子', '兵法', '上兵伐谋', '不战而屈人之兵'],
            'score_threshold': 15
        },
        '三十六计': {
            'keywords': ['三十六计', '走为上计', '声东击西', '围魏救赵'],
            'score_threshold': 12
        },
        '鬼谷子': {
            'keywords': ['鬼谷子', '捭阖', '揣摩', '飞钳', '纵横术'],
            'must_have': ['鬼谷子'],
            'score_threshold': 15
        },
        '毛选战略': {
            'keywords': ['毛泽东选集', '毛选', '矛盾论', '实践论', '论持久战'],
            'must_have': ['毛', '矛盾', '实践', '持久', '战略', '游击'],
            'score_threshold': 12
        },
        '资治通鉴': {
            'keywords': ['资治通鉴', '司马光', '帝王术', '权力'],
            'score_threshold': 12
        },
        '曾国藩': {
            'keywords': ['曾国藩', '曾文正公', '挺经', '冰鉴'],
            'score_threshold': 12
        },
        '职场权谋': {
            'keywords': ['职场政治', '办公室政治', '站队', '派系', '权谋'],
            'score_threshold': 10
        },
        '城府心机': {
            'keywords': ['城府', '心机', '城府深', '城府修炼'],
            'score_threshold': 10
        },
    },
    
    # ===== 领域4：职场能力 =====
    '职场能力': {
        '向上管理': {
            'keywords': ['向上管理', '管理老板', '汇报工作', '争取资源'],
            'score_threshold': 12
        },
        '升职加薪': {
            'keywords': ['升职加薪', '加薪谈判', '晋升', '述职'],
            'score_threshold': 12
        },
        '团队协作': {
            'keywords': ['团队协作', '跨部门协作', '协同', '配合'],
            'exclude': ['管理'],
            'score_threshold': 10
        },
        '团队管理': {
            'keywords': ['团队管理', '带团队', '管人', '领导力'],
            'score_threshold': 12
        },
        '绩效管理': {
            'keywords': ['绩效', 'kpi', 'okr', '绩效考核', '绩效面谈'],
            'score_threshold': 10
        },
        '招聘面试': {
            'keywords': ['招聘', '面试', '面试官', '招人', '人才选拔'],
            'score_threshold': 10
        },
        '培训发展': {
            'keywords': ['培训', '人才发展', '梯队', '继任计划'],
            'score_threshold': 10
        },
        '离职跳槽': {
            'keywords': ['离职', '跳槽', '辞职', '换工作', '裸辞'],
            'score_threshold': 10
        },
    },
    
    # ===== 领域5：沟通表达 =====
    '沟通表达': {
        '高情商沟通': {
            'keywords': ['高情商', '情商', '沟通技巧', '好好说话'],
            'score_threshold': 10
        },
        '谈判说服': {
            'keywords': ['谈判', '说服', '影响力', '共赢'],
            'score_threshold': 10
        },
        '演讲汇报': {
            'keywords': ['演讲', '汇报', 'ppt', '演示', 'presentation'],
            'score_threshold': 10
        },
        '写作表达': {
            'keywords': ['写作', '文案', '公众号', '自媒体写作'],
            'exclude': ['阅读'],
            'score_threshold': 10
        },
        '人脉社交': {
            'keywords': ['人脉', '社交', '圈子', '弱关系', '强关系'],
            'score_threshold': 10
        },
        '饭局应酬': {
            'keywords': ['饭局', '应酬', '酒桌', '请客', '送礼'],
            'score_threshold': 10
        },
        '非暴力沟通': {
            'keywords': ['非暴力沟通', 'nvc', '同理心', '倾听'],
            'score_threshold': 10
        },
        '冲突处理': {
            'keywords': ['冲突', '矛盾', '化解', '调解', '对立'],
            'score_threshold': 10
        },
    },
    
    # ===== 领域6：商业投资 =====
    '商业投资': {
        '价值投资': {
            'keywords': ['价值投资', '巴菲特', '芒格', '护城河', '安全边际'],
            'score_threshold': 12
        },
        '股票投资': {
            'keywords': ['股票', 'a股', '港股', '美股', '炒股'],
            'exclude': ['价值投资'],
            'score_threshold': 10
        },
        '基金理财': {
            'keywords': ['基金', 'etf', '定投', '指数基金', '理财'],
            'score_threshold': 10
        },
        '创业起步': {
            'keywords': ['创业', ' startups', '从0到1', 'mvp'],
            'score_threshold': 10
        },
        '副业变现': {
            'keywords': ['副业', '变现', '睡后收入', '被动收入'],
            'score_threshold': 10
        },
        '商业模式': {
            'keywords': ['商业模式', '商业模型', '盈利模式', '变现模式'],
            'score_threshold': 10
        },
        '第二曲线': {
            'keywords': ['第二曲线', '创新曲线', '转型', '突破'],
            'score_threshold': 10
        },
        '财富自由': {
            'keywords': ['财富自由', '财务自由', 'fire运动', '提早退休'],
            'score_threshold': 10
        },
    },
    
    # ===== 领域7：学习方法 =====
    '学习成长': {
        '高效学习': {
            'keywords': ['高效学习', '学习方法', '学习技巧', '费曼学习法'],
            'score_threshold': 10
        },
        '刻意练习': {
            'keywords': ['刻意练习', '一万小时', ' expert', '刻意训练'],
            'score_threshold': 10
        },
        '阅读方法': {
            'keywords': ['阅读方法', '如何阅读', '读书笔记', '速读'],
            'exclude': ['写作'],
            'score_threshold': 10
        },
        '知识管理': {
            'keywords': ['知识管理', '第二大脑', '知识库', '笔记系统'],
            'score_threshold': 10
        },
        '时间管理': {
            'keywords': ['时间管理', 'gtd', '番茄工作法', '精力管理'],
            'score_threshold': 10
        },
        '习惯养成': {
            'keywords': ['习惯', 'atomic habits', '微习惯', '养成'],
            'score_threshold': 10
        },
        '外语学习': {
            'keywords': ['英语', '雅思', '托福', '口语', '背单词'],
            'score_threshold': 10
        },
        '考证考试': {
            'keywords': ['考证', '考试', '备考', '资格', '证书'],
            'score_threshold': 10
        },
    },
    
    # ===== 领域8：流程方法论 =====
    '流程方法': {
        'SOP标准化': {
            'keywords': ['sop', '标准作业程序', '标准化', '操作手册'],
            'score_threshold': 12
        },
        '流程优化': {
            'keywords': ['流程优化', '流程再造', 'bpr', '精益'],
            'score_threshold': 10
        },
        '闭环管理': {
            'keywords': ['闭环', 'pdca', '闭环思维', '闭环管理'],
            'score_threshold': 10
        },
        '项目管理': {
            'keywords': ['项目管理', 'pm', '敏捷', 'scrum', '看板'],
            'score_threshold': 10
        },
        '数据分析': {
            'keywords': ['数据分析', '数据驱动', '指标', 'dashboard'],
            'score_threshold': 10
        },
        '复盘总结': {
            'keywords': ['复盘', '总结', '事后分析', '事后复盘'],
            'score_threshold': 10
        },
    }
}

def calculate_score(text, rules):
    """计算分类匹配得分"""
    score = 0
    text_lower = text.lower()
    
    # 关键词匹配
    for kw in rules.get('keywords', []):
        if kw.lower() in text_lower:
            score += 10
    
    # 必须词检查
    must_have = rules.get('must_have', [])
    if must_have:
        has_must = any(mh.lower() in text_lower for mh in must_have)
        if not has_must:
            return 0  # 不满足必须条件，直接0分
    
    # 排除词检查
    for ex in rules.get('exclude', []):
        if ex.lower() in text_lower:
            score -= 20
    
    return score

def classify_with_confidence(title, desc, url):
    """带置信度的分类"""
    text = f"{title} {desc or ''} {url or ''}"
    
    best_category = None
    best_score = 0
    all_scores = {}
    
    # 遍历所有分类
    for domain, subcategories in CLASSIFICATION_V2.items():
        for subcat, rules in subcategories.items():
            score = calculate_score(text, rules)
            threshold = rules.get('score_threshold', 10)
            
            full_name = f"{domain}/{subcat}"
            all_scores[full_name] = score
            
            if score >= threshold and score > best_score:
                best_score = score
                best_category = full_name
    
    # 置信度判断
    if best_category:
        # 检查第二名的差距
        sorted_scores = sorted(all_scores.items(), key=lambda x: -x[1])
        if len(sorted_scores) > 1:
            gap = sorted_scores[0][1] - sorted_scores[1][1]
            confidence = 'high' if gap >= 10 else ('medium' if gap >= 5 else 'low')
        else:
            confidence = 'high'
        
        return best_category, best_score, confidence, all_scores
    
    # 无法分类，使用fallback
    return fallback_classify(title, desc), 5, 'fallback', all_scores

def fallback_classify(title, desc):
    """Fallback分类逻辑"""
    text = (title + " " + (desc or "")).lower()
    
    # 硬规则匹配
    if any(k in text for k in ['openclaw', 'clawdbot', 'clawd']):
        return 'AI技术/OpenClaw核心'
    if any(k in text for k in ['孙子', '兵法']):
        return '谋略智慧/孙子兵法'
    if any(k in text for k in ['毛选', '毛泽东', '矛盾论']):
        return '谋略智慧/毛选战略'
    if any(k in text for k in ['鬼谷子', '捭阖']):
        return '谋略智慧/鬼谷子'
    if any(k in text for k in ['cursor', 'trae', 'ai编程']):
        return 'AI技术/AI编程工具'
    if any(k in text for k in ['gpt', 'claude', 'llm', '大模型']):
        return 'AI技术/大模型应用'
    if any(k in text for k in ['向上管理', '管理老板']):
        return '职场能力/向上管理'
    if any(k in text for k in ['升职加薪', '晋升']):
        return '职场能力/升职加薪'
    if any(k in text for k in ['巴菲特', '价值投资']):
        return '商业投资/价值投资'
    if any(k in text for k in ['股票', '炒股']):
        return '商业投资/股票投资'
    if any(k in text for k in ['系统思维', '系统思考']):
        return '思维认知/系统思维'
    if any(k in text for k in ['第一性原理']):
        return '思维认知/第一性原理'
    if any(k in text for k in ['高情商', '沟通']):
        return '沟通表达/高情商沟通'
    if any(k in text for k in ['演讲', '汇报', 'ppt']):
        return '沟通表达/演讲汇报'
    if any(k in text for k in ['sop', '标准化']):
        return '流程方法/SOP标准化'
    if any(k in text for k in ['流程', '优化']):
        return '流程方法/流程优化'
    if any(k in text for k in ['效率', '工具', 'obsidian']):
        return 'AI技术/效率工具'
    if any(k in text for k in ['学习', '方法']):
        return '学习成长/高效学习'
    if any(k in text for k in ['阅读', '读书']):
        return '学习成长/阅读方法'
    
    # 默认归入最相关的
    return '思维认知/结构化思维'

def create_article_id(title, url):
    """生成文章唯一ID"""
    return hashlib.md5(f"{title}_{url}".encode()).hexdigest()

def main():
    """主函数"""
    print("🚀 Cubox超精细化分类系统 V2.0")
    print("="*60)
    
    # 连接数据库
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE FROM ZBOOKMARK ORDER BY ZCREATEDATE DESC")
    articles = cursor.fetchall()
    conn.close()
    
    print(f"📚 总文章数: {len(articles)}")
    
    # 统计
    stats = {}
    confidence_stats = {'high': 0, 'medium': 0, 'low': 0, 'fallback': 0}
    
    # 处理每篇文章
    for idx, (title, url, desc, createdate) in enumerate(articles, 1):
        if not title or not url:
            continue
        
        category, score, confidence, all_scores = classify_with_confidence(
            title, desc or "", url
        )
        
        confidence_stats[confidence] += 1
        stats[category] = stats.get(category, 0) + 1
        
        if idx % 500 == 0:
            print(f"  进度: {idx}/{len(articles)}...")
    
    # 输出统计
    print("\n" + "="*60)
    print("分类统计（按文章数排序）:")
    print("-"*60)
    for cat, count in sorted(stats.items(), key=lambda x: -x[1])[:30]:
        print(f"  {cat}: {count}篇")
    
    print("\n置信度分布:")
    print("-"*60)
    for conf, count in confidence_stats.items():
        print(f"  {conf}: {count}篇")
    
    print(f"\n✅ 完成预览分析")
    print(f"   总分类数: {len(stats)}")
    print(f"   高置信度: {confidence_stats['high']}篇")

if __name__ == "__main__":
    main()
