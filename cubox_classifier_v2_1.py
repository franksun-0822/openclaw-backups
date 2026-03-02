#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox超精细化分类系统 V2.1 - 改进版
- 优化fallback逻辑
- 更智能的层级分类
- 完整同步到Obsidian
"""

import sqlite3
import os
import re
import json
import hashlib
import shutil
from datetime import datetime

CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
SYNC_LOG_V2 = os.path.expanduser("~/.openclaw/workspace/cubox_sync_v2.json")

# 超精细化分类体系 - 72个细类
CLASSIFICATION_V2 = {
    # ===== 领域1：AI技术（9类）=====
    '01-AI技术': {
        '01-OpenClaw核心': {
            'keywords': ['openclaw', 'clawdbot', 'clawhub', 'gateway', 'skill', 'mcp'],
            'must_have_one': ['claw', 'gateway'],
            'weight': 20
        },
        '02-AI Agent': {
            'keywords': ['ai agent', '智能体', 'multi-agent', 'agent团队', 'autogpt'],
            'exclude': ['claw'],
            'weight': 15
        },
        '03-大模型应用': {
            'keywords': ['gpt-4', 'gpt4', 'claude', 'kimi', 'qwen', 'llm', '大模型', 'chatgpt'],
            'exclude': ['claw', 'agent'],
            'weight': 12
        },
        '04-Prompt工程': {
            'keywords': ['prompt', '提示词', '提示工程', '上下文工程'],
            'weight': 12
        },
        '05-RAG知识库': {
            'keywords': ['rag', '知识库', '向量数据库', 'embedding', '检索增强'],
            'weight': 12
        },
        '06-AI编程': {
            'keywords': ['cursor', 'trae', 'windsurf', 'claude code', 'vibe coding', 'ai编程', 'ai写代码', 'github copilot'],
            'weight': 12
        },
        '07-扣子Coze': {
            'keywords': ['coze', '扣子', '字节智能体', '豆包智能体'],
            'weight': 10
        },
        '08-豆包即梦': {
            'keywords': ['豆包', '即梦', 'seedance', '火山引擎', '字节ai'],
            'exclude': ['coze'],
            'weight': 10
        },
        '09-效率工具': {
            'keywords': ['obsidian', 'notion', 'n8n', 'zapier', '自动化工具', '效率工具'],
            'exclude': ['claw'],
            'weight': 10
        },
    },
    
    # ===== 领域2：思维认知（8类）=====
    '02-思维认知': {
        '01-系统思维': {
            'keywords': ['系统思维', '系统思考', '系统动力学', '反馈回路', '增强回路', '系统论'],
            'weight': 12
        },
        '02-第一性原理': {
            'keywords': ['第一性原理', '第一原理', '本质思考', '本质', '根因'],
            'weight': 12
        },
        '03-结构化思维': {
            'keywords': ['结构化思维', 'mece', '金字塔原理', '框架', '体系化', '体系'],
            'exclude': ['系统'],
            'weight': 10
        },
        '04-批判性思维': {
            'keywords': ['批判性思维', '独立思考', '逻辑谬误', '证伪', '质疑'],
            'weight': 10
        },
        '05-概率思维': {
            'keywords': ['概率思维', '贝叶斯', '期望值', '决策树', '费马帕斯卡', '概率'],
            'weight': 10
        },
        '06-二阶思维': {
            'keywords': ['二阶思维', '二阶效应', '连锁反应', ' consequences'],
            'weight': 10
        },
        '07-灰度思维': {
            'keywords': ['灰度思维', '灰度决策', '非黑即白', '模糊'],
            'weight': 10
        },
        '08-反事实思维': {
            'keywords': ['反事实', '虚拟历史', '如果当初', '假设'],
            'weight': 8
        },
    },
    
    # ===== 领域3：传统文化谋略（8类）=====
    '03-谋略智慧': {
        '01-孙子兵法': {
            'keywords': ['孙子兵法', '孙武', '十三篇', '知己知彼', '百战不殆', '上兵伐谋', '不战而屈人之兵'],
            'must_have_one': ['孙子', '兵法'],
            'weight': 15
        },
        '02-三十六计': {
            'keywords': ['三十六计', '走为上计', '声东击西', '围魏救赵', '借刀杀人', '以逸待劳'],
            'weight': 12
        },
        '03-鬼谷子': {
            'keywords': ['鬼谷子', '捭阖', '揣摩', '飞钳', '纵横术', '纵横'],
            'must_have_one': ['鬼谷子'],
            'weight': 15
        },
        '04-毛选战略': {
            'keywords': ['毛泽东选集', '毛选', '矛盾论', '实践论', '论持久战', '毛泽东'],
            'must_have_one': ['毛', '矛盾', '实践', '持久'],
            'weight': 12
        },
        '05-资治通鉴': {
            'keywords': ['资治通鉴', '司马光', '帝王术', '帝王', '君臣'],
            'weight': 12
        },
        '06-曾国藩': {
            'keywords': ['曾国藩', '曾文正公', '挺经', '冰鉴'],
            'weight': 12
        },
        '07-职场权谋': {
            'keywords': ['职场政治', '办公室政治', '站队', '派系', '权谋', '权术'],
            'weight': 10
        },
        '08-城府心机': {
            'keywords': ['城府', '心机', '城府深', '城府修炼', '心机深沉'],
            'weight': 10
        },
    },
    
    # ===== 领域4：职场能力（8类）=====
    '04-职场能力': {
        '01-向上管理': {
            'keywords': ['向上管理', '管理老板', '汇报工作', '争取资源', '向上'],
            'weight': 12
        },
        '02-升职加薪': {
            'keywords': ['升职加薪', '加薪谈判', '晋升', '述职', '升职'],
            'weight': 12
        },
        '03-团队协作': {
            'keywords': ['团队协作', '跨部门协作', '协同', '配合', '合作'],
            'exclude': ['管理', '领导'],
            'weight': 10
        },
        '04-团队管理': {
            'keywords': ['团队管理', '带团队', '管人', '领导力', '领导'],
            'weight': 12
        },
        '05-绩效管理': {
            'keywords': ['绩效', 'kpi', 'okr', '绩效考核', '绩效面谈'],
            'weight': 10
        },
        '06-招聘面试': {
            'keywords': ['招聘', '面试', '面试官', '招人', '人才选拔', '校招'],
            'weight': 10
        },
        '07-培训发展': {
            'keywords': ['培训', '人才发展', '梯队', '继任计划', '培养'],
            'weight': 10
        },
        '08-离职跳槽': {
            'keywords': ['离职', '跳槽', '辞职', '换工作', '裸辞', '离职面谈'],
            'weight': 10
        },
    },
    
    # ===== 领域5：沟通表达（8类）=====
    '05-沟通表达': {
        '01-高情商沟通': {
            'keywords': ['高情商', '情商', '沟通技巧', '好好说话', '会说话'],
            'weight': 10
        },
        '02-谈判说服': {
            'keywords': ['谈判', '说服', '影响力', '共赢', '博弈'],
            'weight': 10
        },
        '03-演讲汇报': {
            'keywords': ['演讲', '汇报', 'ppt', '演示', 'presentation', 'pre'],
            'weight': 10
        },
        '04-写作表达': {
            'keywords': ['写作', '文案', '公众号', '自媒体写作', '文章'],
            'exclude': ['阅读'],
            'weight': 10
        },
        '05-人脉社交': {
            'keywords': ['人脉', '社交', '圈子', '弱关系', '强关系', ' networking'],
            'weight': 10
        },
        '06-饭局应酬': {
            'keywords': ['饭局', '应酬', '酒桌', '请客', '送礼', '饭局文化'],
            'weight': 10
        },
        '07-非暴力沟通': {
            'keywords': ['非暴力沟通', 'nvc', '同理心', '倾听', '共情'],
            'weight': 10
        },
        '08-冲突处理': {
            'keywords': ['冲突', '矛盾', '化解', '调解', '对立', '处理冲突'],
            'weight': 10
        },
    },
    
    # ===== 领域6：商业投资（8类）=====
    '06-商业投资': {
        '01-价值投资': {
            'keywords': ['价值投资', '巴菲特', '芒格', '护城河', '安全边际', '巴菲特致股东信'],
            'weight': 12
        },
        '02-股票投资': {
            'keywords': ['股票', 'a股', '港股', '美股', '炒股', '选股', '技术分析'],
            'exclude': ['价值投资'],
            'weight': 10
        },
        '03-基金理财': {
            'keywords': ['基金', 'etf', '定投', '指数基金', '理财', '基金经理'],
            'weight': 10
        },
        '04-创业起步': {
            'keywords': ['创业', 'startups', '从0到1', 'mvp', '冷启动'],
            'weight': 10
        },
        '05-副业变现': {
            'keywords': ['副业', '变现', '睡后收入', '被动收入', '斜杠'],
            'weight': 10
        },
        '06-商业模式': {
            'keywords': ['商业模式', '商业模型', '盈利模式', '变现模式', '商业画布'],
            'weight': 10
        },
        '07-第二曲线': {
            'keywords': ['第二曲线', '创新曲线', '转型', '突破', '颠覆'],
            'weight': 10
        },
        '08-财富自由': {
            'keywords': ['财富自由', '财务自由', 'fire运动', '提早退休', 'fire'],
            'weight': 10
        },
    },
    
    # ===== 领域7：学习成长（8类）=====
    '07-学习成长': {
        '01-高效学习': {
            'keywords': ['高效学习', '学习方法', '学习技巧', '费曼学习法', '学习法'],
            'weight': 10
        },
        '02-刻意练习': {
            'keywords': ['刻意练习', '一万小时', 'expert', '刻意训练', ' expertise'],
            'weight': 10
        },
        '03-阅读方法': {
            'keywords': ['阅读方法', '如何阅读', '读书笔记', '速读', '阅读技巧'],
            'exclude': ['写作'],
            'weight': 10
        },
        '04-知识管理': {
            'keywords': ['知识管理', '第二大脑', '知识库', '笔记系统', '知识图谱'],
            'weight': 10
        },
        '05-时间管理': {
            'keywords': ['时间管理', 'gtd', '番茄工作法', '精力管理', '时间'],
            'weight': 10
        },
        '06-习惯养成': {
            'keywords': ['习惯', 'atomic habits', '微习惯', '养成', 'habit'],
            'weight': 10
        },
        '07-外语学习': {
            'keywords': ['英语', '雅思', '托福', '口语', '背单词', '外语'],
            'weight': 10
        },
        '08-考证考试': {
            'keywords': ['考证', '考试', '备考', '资格', '证书', 'pmp', 'cpa'],
            'weight': 10
        },
    },
    
    # ===== 领域8：流程方法论（8类）=====
    '08-流程方法': {
        '01-SOP标准化': {
            'keywords': ['sop', '标准作业程序', '标准化', '操作手册', '标准'],
            'weight': 12
        },
        '02-流程优化': {
            'keywords': ['流程优化', '流程再造', 'bpr', '精益', '流程改进'],
            'weight': 10
        },
        '03-闭环管理': {
            'keywords': ['闭环', 'pdca', '闭环思维', '闭环管理', 'pdca循环'],
            'weight': 10
        },
        '04-项目管理': {
            'keywords': ['项目管理', 'pm', '敏捷', 'scrum', '看板', 'kanban'],
            'weight': 10
        },
        '05-数据分析': {
            'keywords': ['数据分析', '数据驱动', '数据指标', '数据分析师', '数据可视化', 'dashboard', 'bi工具', 'sql', 'python数据分析'],
            'exclude': ['ai', 'agent', '思维', '管理', '战略', '兵法'],
            'weight': 15
        },
        '06-复盘总结': {
            'keywords': ['复盘', '总结', '事后分析', '事后复盘', '回顾'],
            'weight': 10
        },
        '07-战略解码': {
            'keywords': ['战略解码', '战略落地', '战略执行', '战略'],
            'weight': 10
        },
        '08-组织设计': {
            'keywords': ['组织设计', '组织架构', '组织发展', 'od', '组织'],
            'weight': 10
        },
    }
}

def calculate_score(text, rules):
    """计算分类得分"""
    score = 0
    text_lower = text.lower()
    
    # 关键词匹配
    for kw in rules.get('keywords', []):
        if kw.lower() in text_lower:
            score += rules.get('weight', 10)
    
    # 必须满足一个
    must_have = rules.get('must_have_one', [])
    if must_have:
        has_one = any(mh.lower() in text_lower for mh in must_have)
        if not has_one:
            return 0
    
    # 排除词
    for ex in rules.get('exclude', []):
        if ex.lower() in text_lower:
            score -= 30
    
    return score

def smart_classify(title, desc, url):
    """智能分类"""
    text = f"{title} {desc or ''} {url or ''}"
    
    best_category = None
    best_score = 0
    
    # 遍历所有分类
    for domain, subcategories in CLASSIFICATION_V2.items():
        for subcat, rules in subcategories.items():
            score = calculate_score(text, rules)
            
            if score > best_score:
                best_score = score
                best_category = f"{domain}/{subcat}"
    
    # 如果没有匹配，使用智能fallback
    if best_score < 5:
        best_category = intelligent_fallback(title, desc)
        best_score = 5
    
    return best_category, best_score

def intelligent_fallback(title, desc):
    """智能Fallback - 基于语义分析"""
    text = (title + " " + (desc or "")).lower()
    
    # 优先级从高到低
    # 1. AI技术类
    if any(k in text for k in ['openclaw', 'clawdbot', 'clawd']):
        return '01-AI技术/01-OpenClaw核心'
    if any(k in text for k in ['cursor', 'trae', 'ai编程', 'ai写代码']):
        return '01-AI技术/06-AI编程'
    if any(k in text for k in ['coze', '扣子']):
        return '01-AI技术/07-扣子Coze'
    if any(k in text for k in ['gpt', 'claude', 'llm', '大模型']):
        return '01-AI技术/03-大模型应用'
    if any(k in text for k in ['obsidian', 'notion', 'n8n']):
        return '01-AI技术/09-效率工具'
    
    # 2. 谋略类
    if any(k in text for k in ['孙子', '兵法', '三十六计']):
        return '03-谋略智慧/01-孙子兵法'
    if any(k in text for k in ['鬼谷子', '捭阖']):
        return '03-谋略智慧/03-鬼谷子'
    if any(k in text for k in ['毛选', '毛泽东', '矛盾论', '持久战']):
        return '03-谋略智慧/04-毛选战略'
    if any(k in text for k in ['曾国藩']):
        return '03-谋略智慧/06-曾国藩'
    
    # 3. 职场类
    if any(k in text for k in ['向上管理', '管理老板']):
        return '04-职场能力/01-向上管理'
    if any(k in text for k in ['升职加薪', '晋升', '升职']):
        return '04-职场能力/02-升职加薪'
    if any(k in text for k in ['团队管理', '带团队', '领导力']):
        return '04-职场能力/04-团队管理'
    if any(k in text for k in ['离职', '跳槽', '辞职']):
        return '04-职场能力/08-离职跳槽'
    
    # 4. 投资类
    if any(k in text for k in ['巴菲特', '价值投资']):
        return '06-商业投资/01-价值投资'
    if any(k in text for k in ['股票', '炒股', 'a股']):
        return '06-商业投资/02-股票投资'
    if any(k in text for k in ['创业', '副业', '赚钱']):
        return '06-商业投资/04-创业起步'
    
    # 5. 沟通类
    if any(k in text for k in ['演讲', '汇报', 'ppt']):
        return '05-沟通表达/03-演讲汇报'
    if any(k in text for k in ['写作', '文案', '公众号']):
        return '05-沟通表达/04-写作表达'
    if any(k in text for k in ['沟通', '情商']):
        return '05-沟通表达/01-高情商沟通'
    if any(k in text for k in ['人脉', '社交', '圈子']):
        return '05-沟通表达/05-人脉社交'
    if any(k in text for k in ['饭局', '应酬', '酒桌']):
        return '05-沟通表达/06-饭局应酬'
    
    # 6. 流程类
    if any(k in text for k in ['sop', '标准化']):
        return '08-流程方法/01-SOP标准化'
    if any(k in text for k in ['流程', '优化']):
        return '08-流程方法/02-流程优化'
    if any(k in text for k in ['闭环', 'pdca']):
        return '08-流程方法/03-闭环管理'
    if any(k in text for k in ['复盘', '总结']):
        return '08-流程方法/06-复盘总结'
    
    # 7. 学习类
    if any(k in text for k in ['阅读', '读书', '看书']):
        return '07-学习成长/03-阅读方法'
    if any(k in text for k in ['学习', '方法', '技巧']):
        return '07-学习成长/01-高效学习'
    if any(k in text for k in ['知识管理', '笔记']):
        return '07-学习成长/04-知识管理'
    if any(k in text for k in ['时间', 'gtd', '番茄']):
        return '07-学习成长/05-时间管理'
    
    # 8. 思维类
    if any(k in text for k in ['系统', '系统思维']):
        return '02-思维认知/01-系统思维'
    if any(k in text for k in ['第一性原理', '本质']):
        return '02-思维认知/02-第一性原理'
    if any(k in text for k in ['思维', '模型', '框架']):
        return '02-思维认知/03-结构化思维'
    
    # 9. 默认 - 根据内容长度判断
    if len(text) > 100 and any(k in text for k in ['如何', '怎么', '方法']):
        return '07-学习成长/01-高效学习'
    
    # 最后默认
    return '02-思维认知/03-结构化思维'

def create_markdown_v2(title, url, desc, category, created_date, score):
    """创建V2版本Markdown"""
    try:
        unix_timestamp = created_date - 978307200
        date_str = datetime.fromtimestamp(unix_timestamp).strftime("%Y-%m-%d")
    except:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 提取领域和细类
    parts = category.split('/')
    domain = parts[0] if len(parts) > 0 else '未知'
    subcat = parts[1] if len(parts) > 1 else '未知'
    
    content = f"""---
title: {title}
date: {date_str}
domain: {domain}
category: {subcat}
full_category: {category}
source: Cubox
ai_version: v2.1
confidence_score: {score}
---

# {title}

## 元信息
- **原文链接**: [{url}]({url})
- **收藏日期**: {date_str}
- **AI分类**: {category}
- **匹配得分**: {score}
- **领域**: {domain}
- **细类**: {subcat}

---

## 核心洞察（待AI提取）

### 一句话总结
（用一句话概括文章核心观点）

### 核心概念
（文章涉及的 key concepts）

---

## 结构化要点（MECE）

### 要点1: （标题）
- **核心内容**: 
- **适用场景**: 
- **操作步骤**: 
- **注意事项**: 

### 要点2: （标题）
- **核心内容**: 
- **适用场景**: 
- **操作步骤**: 
- **注意事项**: 

### 要点3: （标题）
- **核心内容**: 
- **适用场景**: 
- **操作步骤**: 
- **注意事项**: 

---

## 系统思考分析

### 输入（Input）
- **问题/现象**: （文章讨论的核心问题）
- **背景/上下文**: （相关背景信息）
- **约束条件**: （限制因素）

### 过程（Process）
- **核心机制**: （原理/方法论）
- **关键要素**: （重要因素）
- **逻辑链条**: （因果关系）

### 输出（Output）
- **直接结果**: （短期效果）
- **长期影响**: （深远影响）
- **副作用**: （潜在风险）

### 反馈（Feedback）
- **成功指标**: （如何衡量）
- **验证方法**: （如何验证）
- **迭代方向**: （如何改进）

---

## 框架与模型

### 核心框架
（文章提出的任何框架、模型、方法论）

```
框架名称:
├── 要素1: （说明）
├── 要素2: （说明）
├── 要素3: （说明）
└── 关系: （各要素之间的关系）
```

### 应用步骤
1. 步骤1
2. 步骤2
3. 步骤3

---

## Actionable Insights

### 🔴 立即行动（今天）
- [ ] （具体可执行的第一步）

### 🟡 短期实践（本周）
- [ ] （本周内完成的行动）
- [ ] 

### 🟢 长期习惯（持续）
- [ ] （需要培养的习惯）
- [ ] 

---

## 原文摘要
{desc if desc else "暂无摘要"}

---

## 关联知识网络

### 上游知识
- [[ ]] （前置知识/基础概念）
- [[ ]]

### 下游应用
- [[ ]] （实际应用场景）
- [[ ]]

### 横向关联
- [[ ]] （相关主题）
- [[ ]]

---

## 个人思考区

### 关键收获


### 实践想法


### 待验证假设


### 延伸阅读


---

**标签**: #{domain.replace('-', '')} #{subcat.replace('-', '')} #Cubox #AI结构化

_分类算法: V2.1 超精细化分类_  
_处理时间: {datetime.now().strftime("%Y-%m-%d %H:%M")}_  
_匹配得分: {score}_
"""
    return content

def sanitize_filename_v2(title):
    """清理文件名V2"""
    # 移除或替换特殊字符
    title = re.sub(r'[\\/*?:"<>|]', '', title)
    # 限制长度
    if len(title) > 120:
        title = title[:120]
    return title.strip()

def main():
    """主函数"""
    print("🚀 Cubox超精细化分类系统 V2.1")
    print("="*60)
    
    # 清理旧数据
    old_folder = os.path.join(VAULT_PATH, "Cubox智能分类")
    if os.path.exists(old_folder):
        print(f"🗑️  清理旧分类数据: {old_folder}")
        shutil.rmtree(old_folder)
    
    # 连接数据库
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE FROM ZBOOKMARK ORDER BY ZCREATEDATE DESC")
    articles = cursor.fetchall()
    conn.close()
    
    print(f"📚 Cubox总文章数: {len(articles)}")
    print("="*60)
    
    # 统计
    stats = {}
    score_distribution = {'高(≥20)': 0, '中(10-19)': 0, '低(5-9)': 0, 'fallback(5)': 0}
    
    processed = 0
    errors = 0
    
    for idx, (title, url, desc, createdate) in enumerate(articles, 1):
        if not title or not url:
            errors += 1
            continue
        
        # 智能分类
        category, score = smart_classify(title, desc or "", url)
        
        # 统计得分分布
        if score >= 20:
            score_distribution['高(≥20)'] += 1
        elif score >= 10:
            score_distribution['中(10-19)'] += 1
        elif score > 5:
            score_distribution['低(5-9)'] += 1
        else:
            score_distribution['fallback(5)'] += 1
        
        stats[category] = stats.get(category, 0) + 1
        
        # 创建文件夹路径
        folder_path = os.path.join(VAULT_PATH, "Cubox智能分类V2", category)
        os.makedirs(folder_path, exist_ok=True)
        
        # 生成文件名
        filename = sanitize_filename_v2(title) + ".md"
        file_path = os.path.join(folder_path, filename)
        
        # 处理重复文件名
        counter = 1
        original_path = file_path
        while os.path.exists(file_path):
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{counter}{ext}"
            file_path = os.path.join(folder_path, filename)
            counter += 1
        
        # 写入内容
        try:
            content = create_markdown_v2(title, url, desc or "", category, createdate, score)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            processed += 1
            
            if processed % 500 == 0:
                print(f"  ✅ 进度: {processed}/{len(articles)} 篇已处理...")
                
        except Exception as e:
            print(f"  ❌ 错误: {str(e)[:50]}")
            errors += 1
    
    # 输出统计
    print("\n" + "="*60)
    print(f"✅ 处理完成！")
    print(f"   总文章: {len(articles)}")
    print(f"   成功同步: {processed} 篇")
    print(f"   错误: {errors} 篇")
    print("="*60)
    
    print("\n📊 分类统计（按文章数排序，前30）:")
    print("-"*60)
    for cat, count in sorted(stats.items(), key=lambda x: -x[1])[:30]:
        print(f"  {cat}: {count} 篇")
    
    print(f"\n📈 匹配质量分布:")
    print("-"*60)
    for level, count in score_distribution.items():
        percentage = count / processed * 100 if processed > 0 else 0
        print(f"  {level}: {count} 篇 ({percentage:.1f}%)")
    
    print(f"\n📂 文件位置: {VAULT_PATH}/Cubox智能分类V2/")
    print(f"📊 总分类数: {len(stats)} 个细类")

if __name__ == "__main__":
    main()
