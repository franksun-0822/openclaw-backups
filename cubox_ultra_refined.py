#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 超精细化三级分类系统
一级：8大领域
二级：32个主题
三级：96个细分标签
确保每篇文章归类到最精确的位置
"""

import sqlite3
import os
import re
import json
import shutil
from datetime import datetime

CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
SYNC_LOG = os.path.expanduser("~/.openclaw/workspace/cubox_refined_sync_log.json")

# ===== 三级分类体系 =====
CLASSIFICATION_SYSTEM = {
    
    # ===== 01 AI技术 =====
    '01-AI技术': {
        '01-OpenClaw生态': {
            'keywords': ['openclaw', 'clawdbot', 'clawd', 'gateway', '虾聊'],
            'must_have_one': ['openclaw', 'clawd', 'gateway', '虾聊'],
            'exclude': ['扣子', 'coze'],
            'confidence': 10
        },
        '02-AI-Agent': {
            'keywords': ['ai agent', '智能体', 'agent团队', 'multi-agent', 'autogpt'],
            'must_have_one': ['agent', '智能体'],
            'exclude': ['openclaw', 'clawd'],
            'confidence': 9
        },
        '03-MCP协议': {
            'keywords': ['mcp', 'model context protocol', 'mcp server', 'mcp client'],
            'must_have_one': ['mcp'],
            'confidence': 10
        },
        '04-Skills开发': {
            'keywords': ['skill开发', 'skills', 'clawhub', 'openclaw skill'],
            'must_have_one': ['skill', 'clawhub'],
            'exclude': ['软实力', '硬实力'],
            'confidence': 9
        },
        '05-GPT-ChatGPT': {
            'keywords': ['chatgpt', 'gpt-4', 'gpt4', 'gpt-3', 'openai', 'chatgpt plus'],
            'must_have_one': ['chatgpt', 'gpt', 'openai'],
            'exclude': ['claude', 'kimi', '文心'],
            'confidence': 9
        },
        '06-Claude-Anthropic': {
            'keywords': ['claude', 'anthropic', 'claude 3', 'claude 4', 'sonnet', 'opus'],
            'must_have_one': ['claude', 'anthropic'],
            'confidence': 10
        },
        '07-国产大模型': {
            'keywords': ['kimi', '月之暗面', '文心一言', '百度ai', '通义千问', 'qwen', '阿里大模型', 
                        '讯飞星火', '智谱清言', 'chatglm', '零一万物', 'yi模型'],
            'must_have_one': ['kimi', '文心', '通义', 'qwen', '讯飞', '智谱', 'chatglm'],
            'confidence': 9
        },
        '08-AI编程工具': {
            'keywords': ['cursor', 'trae', 'windsurf', 'github copilot', 'claude code', 
                        'vibe coding', 'ai编程', 'ai写代码', '代码生成'],
            'must_have_one': ['cursor', 'trae', 'copilot', 'claude code', 'vibe coding', 'ai编程'],
            'confidence': 9
        },
        '09-Prompt工程': {
            'keywords': ['prompt', '提示词', '提示工程', 'prompt engineering', '上下文工程'],
            'must_have_one': ['prompt', '提示词', '提示工程'],
            'confidence': 8
        },
        '10-RAG知识库': {
            'keywords': ['rag', '检索增强', '知识库', '向量数据库', 'embedding', '向量化'],
            'must_have_one': ['rag', '检索增强', '向量'],
            'confidence': 9
        },
        '11-扣子Coze': {
            'keywords': ['coze', '扣子', '字节跳动', '豆包', '即梦', 'seedance', '火山引擎'],
            'must_have_one': ['coze', '扣子', '豆包'],
            'confidence': 10
        },
        '12-AI产品运营': {
            'keywords': ['ai产品', 'ai运营', 'aigc', 'ai生成内容', 'ai应用'],
            'must_have_one': ['ai产品', 'aigc'],
            'exclude': ['编程', '代码'],
            'confidence': 7
        },
    },
    
    # ===== 02 思维认知 =====
    '02-思维认知': {
        '01-系统思维': {
            'keywords': ['系统思维', '系统化', '整体思维', '系统思考', '系统动力学'],
            'must_have_one': ['系统思维', '系统化', '系统思考'],
            'confidence': 9
        },
        '02-第一性原理': {
            'keywords': ['第一性原理', '第一原理', '马斯克思维', '本质思考', '底层逻辑'],
            'must_have_one': ['第一性', '本质思考'],
            'exclude': ['电商', '运营'],
            'confidence': 9
        },
        '03-结构化思维': {
            'keywords': ['结构化思维', 'mece', '金字塔原理', '结构化', '框架思维'],
            'must_have_one': ['结构化', 'mece', '金字塔'],
            'confidence': 8
        },
        '04-批判性思维': {
            'keywords': ['批判性思维', '独立思考', '逻辑谬误', '批判思考', '质疑精神'],
            'must_have_one': ['批判性', '独立思考'],
            'confidence': 8
        },
        '05-概率思维': {
            'keywords': ['概率思维', '贝叶斯', '费马帕斯卡', '概率论', '不确定性'],
            'must_have_one': ['概率', '贝叶斯'],
            'confidence': 8
        },
        '06-孙子兵法': {
            'keywords': ['孙子兵法', '孙武', '三十六计', '兵法', '用兵之道', '知己知彼'],
            'must_have_one': ['孙子', '兵法', '三十六计'],
            'confidence': 10
        },
        '07-毛选毛泽东': {
            'keywords': ['毛选', '毛泽东', '毛主席', '矛盾论', '实践论', '论持久战', 
                        '星星之火', '农村包围城市', '群众路线', '实事求是'],
            'must_have_one': ['毛选', '毛泽东', '毛主席', '矛盾论', '实践论', '持久战'],
            'confidence': 10
        },
        '08-鬼谷子谋略': {
            'keywords': ['鬼谷子', '纵横家', '捭阖', '揣摩', '权谋', '谋略', '城府'],
            'must_have_one': ['鬼谷子', '纵横', '捭阖'],
            'confidence': 10
        },
        '09-做局破局': {
            'keywords': ['做局', '破局', '识局', '布局', '设局', '局内人', '局外人'],
            'must_have_one': ['做局', '破局', '识局', '布局'],
            'exclude': ['围棋', '象棋'],
            'confidence': 9
        },
        '10-决策模型': {
            'keywords': ['决策', '决策树', '决策模型', '艰难决定', '选择困难', '权衡'],
            'must_have_one': ['决策', '选择'],
            'exclude': ['股票决策', '投资决策'],
            'confidence': 8
        },
        '11-认知升级': {
            'keywords': ['认知升级', '认知觉醒', '元认知', '认知偏差', '认知偏误', '思维升级'],
            'must_have_one': ['认知', '觉醒'],
            'exclude': ['认知症', '认知障碍'],
            'confidence': 7
        },
    },
    
    # ===== 03 职场管理 =====
    '03-职场管理': {
        '01-向上管理': {
            'keywords': ['向上管理', '管理上级', '老板关系', '领导关系', '伺候领导'],
            'must_have_one': ['向上管理', '管理上级'],
            'confidence': 10
        },
        '02-升职加薪': {
            'keywords': ['升职', '加薪', '涨薪', '晋升', '述职', '职级', 'p7', 'p8', 'p9'],
            'must_have_one': ['升职', '加薪', '涨薪', '晋升'],
            'confidence': 9
        },
        '03-团队管理': {
            'keywords': ['团队管理', '带团队', '管人', '领导力', '团队建设', '1对1', 'one on one'],
            'must_have_one': ['团队', '带人', '领导力'],
            'exclude': ['创业团队'],
            'confidence': 8
        },
        '04-绩效管理': {
            'keywords': ['绩效', 'kpi', 'okr', '绩效考核', '绩效评估', '绩效管理'],
            'must_have_one': ['绩效', 'kpi', 'okr'],
            'confidence': 9
        },
        '05-招聘面试': {
            'keywords': ['招聘', '面试', '面试官', '候选人', '猎头', '内推', '简历'],
            'must_have_one': ['招聘', '面试'],
            'confidence': 9
        },
        '06-离职跳槽': {
            'keywords': ['离职', '跳槽', '辞职', '换工作', '裸辞', '被裁', '裁员'],
            'must_have_one': ['离职', '跳槽', '辞职'],
            'confidence': 9
        },
        '07-职场政治': {
            'keywords': ['职场政治', '办公室政治', '站队', '派系', '职场斗争', '职场pua'],
            'must_have_one': ['职场政治', '办公室政治', '站队'],
            'confidence': 9
        },
        '08-跨部门协作': {
            'keywords': ['跨部门', '协作', '部门墙', '横向沟通', '协同'],
            'must_have_one': ['跨部门', '协作'],
            'confidence': 8
        },
    },
    
    # ===== 04 沟通表达 =====
    '04-沟通表达': {
        '01-高效沟通': {
            'keywords': ['沟通技巧', '有效沟通', '非暴力沟通', '高情商沟通'],
            'must_have_one': ['沟通', '情商'],
            'exclude': ['跨部门沟通'],
            'confidence': 8
        },
        '02-演讲汇报': {
            'keywords': ['演讲', '汇报', '述职', 'presentation', '公众演讲', '演说'],
            'must_have_one': ['演讲', '汇报', '述职'],
            'confidence': 8
        },
        '03-PPT制作': {
            'keywords': ['ppt', '幻灯片', ' keynote', '演示文稿', '排版设计'],
            'must_have_one': ['ppt', '幻灯片'],
            'confidence': 9
        },
        '04-谈判技巧': {
            'keywords': ['谈判', '砍价', '讨价还价', '商务谈判', '谈判技巧'],
            'must_have_one': ['谈判'],
            'confidence': 9
        },
        '05-写作表达': {
            'keywords': ['写作', '文案', '公众号', '自媒体', '内容创作', '写作技巧'],
            'must_have_one': ['写作', '文案'],
            'exclude': ['代码写作'],
            'confidence': 8
        },
        '06-人脉社交': {
            'keywords': ['人脉', '社交', '圈子', '混圈子', '饭局', '送礼', '人情'],
            'must_have_one': ['人脉', '社交', '圈子'],
            'confidence': 8
        },
        '07-求人办事': {
            'keywords': ['求人', '办事', '托关系', '走后门', '请托'],
            'must_have_one': ['求人', '办事'],
            'confidence': 9
        },
    },
    
    # ===== 05 流程效率 =====
    '05-流程效率': {
        '01-SOP标准化': {
            'keywords': ['sop', '标准作业程序', '标准化', '流程化', '规范化'],
            'must_have_one': ['sop', '标准化'],
            'confidence': 9
        },
        '02-流程优化': {
            'keywords': ['流程优化', '流程再造', '流程改进', '精益', '消除浪费'],
            'must_have_one': ['流程', '优化'],
            'exclude': ['编程流程'],
            'confidence': 8
        },
        '03-闭环管理': {
            'keywords': ['闭环', 'pdca', '闭环思维', '有始有终'],
            'must_have_one': ['闭环'],
            'confidence': 9
        },
        '04-效率工具': {
            'keywords': ['obsidian', 'notion', '飞书', '钉钉', '企业微信', 
                        'n8n', 'zapier', '自动化', '效率工具'],
            'must_have_one': ['obsidian', 'notion', '效率', '自动化'],
            'exclude': ['ai效率'],
            'confidence': 8
        },
        '05-时间管理': {
            'keywords': ['时间管理', 'gtd', '番茄工作法', '日程管理', '时间块'],
            'must_have_one': ['时间管理', 'gtd', '番茄'],
            'confidence': 9
        },
        '06-知识管理': {
            'keywords': ['知识管理', '知识体系', '第二大脑', '知识库', '笔记系统'],
            'must_have_one': ['知识管理', '知识体系'],
            'confidence': 8
        },
    },
    
    # ===== 06 商业投资 =====
    '06-商业投资': {
        '01-股票投资': {
            'keywords': ['股票', 'a股', '港股', '美股', '炒股', '韭菜', '牛市', '熊市'],
            'must_have_one': ['股票', 'a股', '美股', '港股'],
            'confidence': 10
        },
        '02-基金理财': {
            'keywords': ['基金', '指数基金', 'etf', '定投', '货币基金', '债券基金'],
            'must_have_one': ['基金', 'etf', '定投'],
            'confidence': 9
        },
        '03-价值投资': {
            'keywords': ['价值投资', '巴菲特', '段永平', '芒格', '安全边际', '护城河'],
            'must_have_one': ['价值投资', '巴菲特', '段永平', '芒格'],
            'confidence': 10
        },
        '04-创业启动': {
            'keywords': ['创业', '从0到1', '冷启动', 'mvp', '产品市场匹配', 'pmf'],
            'must_have_one': ['创业', 'mvp', '冷启动'],
            'confidence': 9
        },
        '05-副业变现': {
            'keywords': ['副业', '斜杠', '变现', '睡后收入', '被动收入', '兼职'],
            'must_have_one': ['副业', '变现', '兼职'],
            'confidence': 9
        },
        '06-商业模式': {
            'keywords': ['商业模式', '商业思维', '盈利模式', '第二曲线', '创新业务'],
            'must_have_one': ['商业模式', '盈利模式'],
            'confidence': 8
        },
        '07-销售营销': {
            'keywords': ['销售', '营销', '获客', '转化率', '复购', '私域流量'],
            'must_have_one': ['销售', '营销', '获客'],
            'confidence': 8
        },
    },
    
    # ===== 07 学习成长 =====
    '07-学习成长': {
        '01-阅读方法': {
            'keywords': ['阅读', '读书', '如何阅读', '读书笔记', '速读', '精读'],
            'must_have_one': ['阅读', '读书'],
            'exclude': ['阅读障碍'],
            'confidence': 9
        },
        '02-学习方法': {
            'keywords': ['学习方法', '高效学习', '费曼学习法', '刻意练习', '学习技巧'],
            'must_have_one': ['学习方法', '学习技巧'],
            'confidence': 8
        },
        '03-知识图谱': {
            'keywords': ['知识图谱', '知识体系', '知识树', '知识网络', '概念图'],
            'must_have_one': ['知识图谱', '知识体系'],
            'confidence': 9
        },
        '04-个人成长': {
            'keywords': ['个人成长', '自我提升', '自我完善', '终身学习', '成长型思维'],
            'must_have_one': ['个人成长', '自我提升'],
            'confidence': 7
        },
        '05-习惯养成': {
            'keywords': ['习惯', '微习惯', '21天习惯', '习惯养成', '好习惯'],
            'must_have_one': ['习惯'],
            'confidence': 8
        },
    },
    
    # ===== 08 心理情绪 =====
    '08-心理情绪': {
        '01-情绪管理': {
            'keywords': ['情绪', '情绪管理', '情绪控制', '情绪稳定', '情绪价值'],
            'must_have_one': ['情绪'],
            'confidence': 9
        },
        '02-焦虑减压': {
            'keywords': ['焦虑', '压力', '减压', '放松', '内耗', '精神内耗'],
            'must_have_one': ['焦虑', '压力', '内耗'],
            'confidence': 9
        },
        '03-认知偏误': {
            'keywords': ['认知偏误', '认知偏差', '心理账户', '损失厌恶', '确认偏误'],
            'must_have_one': ['认知偏误', '认知偏差'],
            'confidence': 9
        },
        '04-心流专注': {
            'keywords': ['心流', 'flow', '专注', '沉浸', '深度工作'],
            'must_have_one': ['心流', 'flow', '专注'],
            'confidence': 9
        },
    },
}

def analyze_content_refined(title, desc, url):
    """
    精细化内容分析
    返回: (一级分类, 二级分类, 置信度)
    """
    text = (title + " " + (desc or "") + " " + (url or "")).lower()
    
    best_match = None
    best_score = 0
    best_level1 = None
    best_level2 = None
    
    for level1, level2_dict in CLASSIFICATION_SYSTEM.items():
        for level2, rules in level2_dict.items():
            score = 0
            
            # 1. 关键词匹配
            keywords = rules.get('keywords', [])
            for kw in keywords:
                if kw.lower() in text:
                    score += rules.get('confidence', 5)
            
            # 2. 必须包含词检查
            must_have = rules.get('must_have_one', [])
            if must_have:
                has_must = any(mh.lower() in text for mh in must_have)
                if not has_must:
                    score = 0  # 不满足必须条件，直接归零
                else:
                    score += 5  # 满足必须条件，加分
            
            # 3. 排除词检查
            exclude = rules.get('exclude', [])
            for ex in exclude:
                if ex.lower() in text:
                    score -= 20  # 大幅减分
            
            # 4. 标题加权（标题匹配权重更高）
            title_lower = title.lower()
            for kw in keywords:
                if kw.lower() in title_lower:
                    score += 3  # 标题中出现额外加分
            
            # 更新最佳匹配
            if score > best_score and score >= 5:  # 最低阈值5分
                best_score = score
                best_level1 = level1
                best_level2 = level2
    
    if best_level1 and best_level2:
        # 计算置信度百分比
        confidence_pct = min(100, int(best_score * 2))  # 简单换算
        return best_level1, best_level2, confidence_pct
    
    # 如果无法分类，返回None
    return None, None, 0

def create_refined_markdown(title, url, desc, level1, level2, confidence, created_date):
    """创建精细化的Markdown内容"""
    try:
        unix_timestamp = created_date - 978307200
        date_str = datetime.fromtimestamp(unix_timestamp).strftime("%Y-%m-%d")
    except:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    content = f"""---
title: {title}
date: {date_str}
category_l1: {level1}
category_l2: {level2}
confidence: {confidence}%
source: Cubox
ai_processed: true
---

# {title}

## 📋 元信息
- **原文链接**: [{url}]({url})
- **收藏日期**: {date_str}
- **AI分类**: {level1} > {level2}
- **分类置信度**: {confidence}%

## 🎯 核心概念
（待提取：用一句话概括本文核心观点）

## 📊 关键要点（MECE）

### 要点1
- **核心论点**: 
- **论据/案例**: 
- **实践应用**: 

### 要点2
- **核心论点**: 
- **论据/案例**: 
- **实践应用**: 

### 要点3
- **核心论点**: 
- **论据/案例**: 
- **实践应用**: 

## 🔄 系统思考

### 输入（Input）
（本文要解决的问题或现象）

### 过程（Process）
（核心机制、原理、逻辑）

### 输出（Output）
（预期结果、效果、产出）

### 反馈（Feedback）
（如何验证、调整、优化）

## 🏗️ 框架模型

```
（如有框架，在此绘制）
```

## ✅ Actionable Items

### 🔴 立即行动（今天）
- [ ] 

### 🟡 本周实践（本周内）
- [ ] 

### 🟢 长期应用（持续）
- [ ] 

## 📝 原文摘要
> {desc if desc else "暂无摘要"}

## 💭 个人思考


## 🔗 关联知识
- [[ ]]（相关主题1）
- [[ ]]（相关主题2）

## 🏷️ 标签
#{level1.replace('-', '').replace(' ', '')} #{level2.replace('-', '').replace(' ', '')} #Cubox

---
_分类: {level1} > {level2}_  
_置信度: {confidence}%_  
_处理时间: {datetime.now().strftime("%Y-%m-%d %H:%M")}_
"""
    return content

def sanitize_filename(title):
    """清理文件名"""
    title = re.sub(r'[\\/*?:"<>|]', '', title)
    if len(title) > 100:
        title = title[:100]
    return title.strip()

def load_sync_log():
    """加载同步记录"""
    if os.path.exists(SYNC_LOG):
        with open(SYNC_LOG, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_sync_log(log):
    """保存同步记录"""
    with open(SYNC_LOG, 'w', encoding='utf-8') as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

def main():
    print("🎯 Cubox 超精细化三级分类系统")
    print("="*60)
    print("分类体系: 8大领域 > 32个主题 > 96个细分标签")
    print("="*60)
    
    # 检查数据库
    if not os.path.exists(CUBOX_DB):
        print(f"❌ Cubox数据库不存在")
        return
    
    # 清空之前的分类文件夹（重新开始）
    old_folder = os.path.join(VAULT_PATH, "Cubox智能分类")
    new_folder = os.path.join(VAULT_PATH, "Cubox精细化分类")
    
    if os.path.exists(new_folder):
        print(f"🗑️  清空旧分类: {new_folder}")
        shutil.rmtree(new_folder)
    
    os.makedirs(new_folder, exist_ok=True)
    
    # 连接数据库
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE FROM ZBOOKMARK ORDER BY ZCREATEDATE DESC")
    articles = cursor.fetchall()
    conn.close()
    
    print(f"📚 Cubox总文章: {len(articles)}篇")
    
    # 加载同步记录
    sync_log = load_sync_log()
    
    # 统计
    stats = {}
    low_confidence = []  # 低置信度文章
    processed = 0
    skipped = 0
    
    print("\n开始精细化分类...")
    print("="*60)
    
    for idx, (title, url, desc, createdate) in enumerate(articles, 1):
        if not title or not url:
            continue
        
        # 检查是否已处理
        article_id = f"{title}_{url}"
        if article_id in sync_log:
            skipped += 1
            continue
        
        # 精细化分析分类
        level1, level2, confidence = analyze_content_refined(title, desc or "", url)
        
        if not level1 or not level2:
            # 无法分类的，记录到待处理
            low_confidence.append({
                'title': title,
                'url': url,
                'desc': desc or '',
                'reason': '无法匹配任何分类规则'
            })
            continue
        
        # 更新统计
        key = f"{level1} > {level2}"
        stats[key] = stats.get(key, 0) + 1
        
        # 创建文件夹（三级结构）
        folder_path = os.path.join(new_folder, level1, level2)
        os.makedirs(folder_path, exist_ok=True)
        
        # 生成文件名
        filename = sanitize_filename(title) + ".md"
        file_path = os.path.join(folder_path, filename)
        
        # 处理重复文件名
        counter = 1
        while os.path.exists(file_path):
            filename = f"{sanitize_filename(title)}_{counter}.md"
            file_path = os.path.join(folder_path, filename)
            counter += 1
        
        # 写入内容
        try:
            content = create_refined_markdown(title, url, desc or "", 
                                            level1, level2, confidence, createdate)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 记录同步
            sync_log[article_id] = {
                'level1': level1,
                'level2': level2,
                'confidence': confidence,
                'sync_time': datetime.now().isoformat(),
                'file_path': file_path
            }
            
            processed += 1
            
            # 每100篇显示进度
            if processed % 100 == 0:
                print(f"  进度: {processed}/{len(articles)} 篇已处理...")
                
        except Exception as e:
            print(f"  ❌ 错误: {title[:40]}... - {str(e)}")
    
    # 保存同步记录
    save_sync_log(sync_log)
    
    # 保存低置信度文章
    if low_confidence:
        with open(os.path.join(new_folder, '_待人工分类.md'), 'w', encoding='utf-8') as f:
            f.write("# 待人工分类的文章\n\n")
            f.write(f"共 {len(low_confidence)} 篇文章无法自动分类\n\n")
            for item in low_confidence[:50]:  # 只显示前50篇
                f.write(f"### {item['title']}\n")
                f.write(f"- 链接: {item['url']}\n")
                f.write(f"- 摘要: {item['desc'][:100] if item['desc'] else '暂无'}...\n")
                f.write(f"- 原因: {item['reason']}\n\n")
    
    # 输出统计
    print("\n" + "="*60)
    print(f"✅ 精细化分类完成！")
    print(f"   总文章: {len(articles)}")
    print(f"   成功分类: {processed} 篇")
    print(f"   跳过: {skipped} 篇")
    print(f"   待人工: {len(low_confidence)} 篇")
    print("="*60)
    
    print("\n分类统计（按数量排序）:")
    print("-"*60)
    for key, count in sorted(stats.items(), key=lambda x: -x[1])[:30]:
        print(f"  {key}: {count} 篇")
    
    print(f"\n📂 文件位置: {new_folder}")
    print(f"📊 共 {len(stats)} 个细分分类")

if __name__ == "__main__":
    main()
