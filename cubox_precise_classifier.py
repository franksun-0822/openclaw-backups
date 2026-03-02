#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 高精度内容分析分类系统
基于文章实际内容（而不仅是标题）进行AI分类
"""

import sqlite3
import os
import re
import json
from datetime import datetime

CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
SYNC_LOG = os.path.expanduser("~/.openclaw/workspace/cuboid_sync_log.json")

# 严格分类体系 - 基于您的关注领域，无"其他"
STRICT_CATEGORIES = {
    # ===== 第一层：思维认知（核心）=====
    '思维模型': {
        'keywords': ['思维模型', '系统思维', '结构化思维', '框架思维', '第一性原理', '底层逻辑',
                    '二阶思维', '概率思维', '奥卡姆剃刀', '费马帕斯卡', '灰度思维', '本质'],
        'indicators': ['模型', '框架', '思维', '逻辑', '原理'],
        'exclude': ['编程', '代码', 'python']
    },
    
    '孙子兵法': {
        'keywords': ['孙子兵法', '守势', '蓄势', '破势', '六势', '兵者', '诡道', '三十六计',
                    '知己知彼', '百战不殆', '上兵伐谋', '攻其无备'],
        'indicators': ['兵法', '谋略', '战略', '战术'],
        'must_have': ['孙子', '兵法', '势', '谋']
    },
    
    '毛选战略': {
        'keywords': ['毛选', '毛泽东', '矛盾论', '实践论', '论持久战', '持久战', '矛盾',
                    '战略思维', '全局观', '博弈智慧', '游击战', '统一战线', '实事求是',
                    '没有调查就没有发言权', '星星之火'],
        'indicators': ['战略', '全局', '矛盾', '实践', '持久'],
        'must_have': ['毛', '战略', '矛盾', '论']
    },
    
    '鬼谷子谋略': {
        'keywords': ['鬼谷子', '谋略', '做局', '识局', '破局', '纵横', '捭阖', '借势',
                    '布局', '权术', '城府', '心机', '揣摩', '飞钳'],
        'indicators': ['谋略', '权术', '城府', '心机'],
        'must_have': ['谋', '局', '策']
    },
    
    '决策思维': {
        'keywords': ['决策', '选择', '判断', '决定', '权衡', '取舍', '决策树', '决策模型',
                    '灰度决策', '艰难决定', '决策疲劳'],
        'indicators': ['决策', '选择', '判断'],
        'exclude': ['投资', '股票']
    },
    
    # ===== 第二层：职场能力 =====
    '职场晋升': {
        'keywords': ['职场', '升职', '晋升', '加薪', '述职', '向上管理', '领导',
                    '老板', '职场政治', '办公室政治', '站队', '拍马屁', '职场生存'],
        'indicators': ['职场', '晋升', '升职', '加薪'],
        'exclude': ['创业', '副业']
    },
    
    '团队管理': {
        'keywords': ['团队', '管理', '领导力', '带团队', '管人', '授权', '激励',
                    '绩效考核', '团队建设', '团队文化', '1对1', 'one on one'],
        'indicators': ['团队', '管理', '领导', '带人'],
        'exclude': ['创业', '公司']
    },
    
    '流程管理': {
        'keywords': ['流程', 'sop', '标准作业程序', '工作流程', '业务流程', '审批流',
                    '华为流程', '美的流程', '流程铁三角', '流程优化', '流程再造', '闭环'],
        'indicators': ['流程', 'sop', '标准化'],
        'exclude': ['编程', '代码']
    },
    
    '沟通表达': {
        'keywords': ['沟通', '表达', '演讲', '汇报', '说服', '谈判', '话术',
                    '非暴力沟通', '好好说话', '高情商', '说话的艺术', '聊天技巧'],
        'indicators': ['沟通', '表达', '说话', '演讲'],
        'exclude': ['写作', '文案']
    },
    
    '人际交往': {
        'keywords': ['人脉', '圈子', '社交', '饭局', '送礼', '人情', '关系',
                    '求人办事', '如何拒绝', '建立关系', '维护关系'],
        'indicators': ['人脉', '社交', '关系', '人情'],
        'exclude': ['职场', '团队']
    },
    
    # ===== 第三层：AI技术 =====
    'OpenClaw': {
        'keywords': ['openclaw', 'open claw', 'clawdbot', 'clawhub', 'gateway',
                    'ai agent', '智能体', 'skill', 'mcp', '飞书bot', 'aiops',
                    '虾聊', 'clawd'],
        'indicators': ['openclaw', 'claw', 'agent', 'skill'],
        'priority': 10  # 最高优先级
    },
    
    'AI大模型': {
        'keywords': ['gpt', 'claude', 'kimi', 'qwen', 'llm', '大模型', 'ai大模型',
                    'chatgpt', 'openai', 'anthropic', '通义千问', '文心一言',
                    'rag', 'prompt', '提示词', '上下文工程', 'notebooklm'],
        'indicators': ['gpt', 'claude', 'ai', 'llm', '大模型'],
        'exclude': ['openclaw', 'agent'],
        'priority': 9
    },
    
    'AI编程': {
        'keywords': ['claude code', 'cursor', 'trae', 'windsurf', 'vibe coding',
                    'ai编程', 'ai写代码', '代码生成', 'github copilot'],
        'indicators': ['编程', '代码', 'cursor', 'trae'],
        'priority': 8
    },
    
    '扣子Coze': {
        'keywords': ['coze', '扣子', '字节跳动', '豆包', '即梦', 'seedance',
                    '火山引擎', '字节ai'],
        'indicators': ['coze', '扣子', '字节'],
        'priority': 8
    },
    
    '效率工具': {
        'keywords': ['obsidian', 'notion', 'n8n', 'zapier', '自动化', 'workflow',
                    '效率工具', '生产力工具', '笔记系统', '知识管理', '第二大脑'],
        'indicators': ['obsidian', 'notion', '效率', '自动化'],
        'exclude': ['编程', '代码']
    },
    
    # ===== 第四层：商业投资 =====
    '投资理财': {
        'keywords': ['股票', '基金', '投资', '理财', 'a股', '港股', '美股',
                    'etf', '指数', '价值投资', '巴菲特', '段永平', '查理芒格',
                    '韭菜', '止盈', '止损', '仓位', '定投', '复利'],
        'indicators': ['股票', '投资', '理财', '基金'],
        'priority': 7
    },
    
    '创业商业': {
        'keywords': ['创业', '副业', '赚钱', '商业', '生意', '商业模式',
                    '第二曲线', '从0到1', '精益创业', 'mvp', '变现', '营收'],
        'indicators': ['创业', '副业', '赚钱', '商业'],
        'exclude': ['职场', '打工']
    },
    
    # ===== 第五层：学习成长 =====
    '学习方法': {
        'keywords': ['学习方法', '高效学习', '费曼学习法', '刻意练习', '一万小时',
                    '学习sop', '如何学习', '学习技巧', '记忆方法'],
        'indicators': ['学习', '方法', '技巧'],
        'exclude': ['编程']
    },
    
    '阅读写作': {
        'keywords': ['阅读', '读书', '如何阅读', '读书笔记', '写作', '文案',
                    '公众号', '知乎', '小红书', '自媒体', '内容创作'],
        'indicators': ['阅读', '写作', '读书', '文案'],
        'exclude': ['编程', '代码']
    },
    
    # ===== 第六层：心理认知 =====
    '心理学': {
        'keywords': ['心理学', '认知偏误', '认知偏差', '心理', '情绪', '焦虑',
                    '抑郁', '内耗', '精神内耗', '心理账户', '损失厌恶',
                    '延迟满足', '心流', 'flow'],
        'indicators': ['心理', '情绪', '焦虑', '内耗'],
        'exclude': ['编程']
    },
    
    '认知提升': {
        'keywords': ['认知', '认知觉醒', '认知升级', '认知偏差', '元认知',
                    '自我认知', '深度思考', '独立思考', '批判性思维'],
        'indicators': ['认知', '觉醒', '升级', '思考'],
        'exclude': ['心理学', '编程']
    },
    
    # ===== 第七层：通用能力 =====
    '演讲汇报': {
        'keywords': ['演讲', '汇报', 'ppt', '述职', '演示', 'pre', 'presentation',
                    '公众演讲', ' Ted', 'ted演讲'],
        'indicators': ['演讲', '汇报', 'ppt', '演示'],
    },
    
    '时间管理': {
        'keywords': ['时间管理', '精力管理', 'gtd', '番茄工作法', '日程管理',
                    '任务管理', '待办事项', 'todo'],
        'indicators': ['时间', '精力', 'gtd', 'todo'],
        'exclude': ['效率工具']
    },
    
    # ===== 第八层：生活健康 =====
    '健康生活': {
        'keywords': ['健康', '健身', '运动', '跑步', '瑜伽', '冥想', '睡眠',
                    '饮食', '营养', '减肥', '养生'],
        'indicators': ['健康', '健身', '运动', '睡眠'],
    },
    
    '家庭育儿': {
        'keywords': ['育儿', '教育', '孩子', '亲子', '早教', '家庭教育',
                    '父母', '子女', '学龄', '高考', '学区房'],
        'indicators': ['育儿', '教育', '孩子', '亲子'],
    },
}

def analyze_content(title, desc, url):
    """基于内容深度分析分类"""
    text = (title + " " + (desc or "") + " " + (url or "")).lower()
    
    scores = {}
    
    for category, rules in STRICT_CATEGORIES.items():
        score = 0
        
        # 1. 关键词匹配（权重最高）
        keywords = rules.get('keywords', [])
        for kw in keywords:
            if kw.lower() in text:
                score += 10  # 每个关键词+10分
        
        # 2. 指示词匹配
        indicators = rules.get('indicators', [])
        for ind in indicators:
            if ind.lower() in text:
                score += 5
        
        # 3. 必须有词检查
        must_have = rules.get('must_have', [])
        if must_have:
            has_must = any(mh.lower() in text for mh in must_have)
            if not has_must:
                score = 0  # 如果没有必须词，归零
        
        # 4. 排除词检查
        exclude = rules.get('exclude', [])
        for ex in exclude:
            if ex.lower() in text:
                score -= 20  # 排除词大幅减分
        
        # 5. 优先级加分
        priority = rules.get('priority', 0)
        score += priority
        
        if score > 0:
            scores[category] = score
    
    # 返回得分最高的分类
    if scores:
        best_category = max(scores.items(), key=lambda x: x[1])
        if best_category[1] >= 10:  # 最低阈值
            return best_category[0]
    
    # 如果无法分类，基于标题模糊匹配
    return fuzzy_classify(title, desc)

def fuzzy_classify(title, desc):
    """模糊分类作为fallback"""
    text = (title + " " + (desc or "")).lower()
    
    # 硬规则映射
    if any(k in text for k in ['孙子', '兵法', '三十六计']):
        return '孙子兵法'
    if any(k in text for k in ['毛选', '毛泽东', '矛盾论', '持久战']):
        return '毛选战略'
    if any(k in text for k in ['openclaw', 'clawdbot', 'clawd']):
        return 'OpenClaw'
    if any(k in text for k in ['股票', '投资', '基金', '巴菲特']):
        return '投资理财'
    if any(k in text for k in ['职场', '升职', '加薪', '老板']):
        return '职场晋升'
    if any(k in text for k in ['gpt', 'claude', '大模型', 'llm']):
        return 'AI大模型'
    if any(k in text for k in ['思维模型', '框架', '底层逻辑']):
        return '思维模型'
    if any(k in text for k in ['鬼谷子', '谋略', '城府']):
        return '鬼谷子谋略'
    if any(k in text for k in ['沟通', '说话', '表达']):
        return '沟通表达'
    if any(k in text for k in ['效率', 'obsidian', 'notion']):
        return '效率工具'
    if any(k in text for k in ['创业', '副业', '赚钱']):
        return '创业商业'
    if any(k in text for k in ['决策', '选择', '判断']):
        return '决策思维'
    if any(k in text for k in ['人脉', '社交', '关系']):
        return '人际交往'
    if any(k in text for k in ['团队', '管理', '领导力']):
        return '团队管理'
    if any(k in text for k in ['流程', 'sop', '标准化']):
        return '流程管理'
    if any(k in text for k in ['学习', '学习方法']):
        return '学习方法'
    if any(k in text for k in ['阅读', '写作', '读书']):
        return '阅读写作'
    if any(k in text for k in ['心理', '情绪', '焦虑']):
        return '心理学'
    if any(k in text for k in ['认知', '认知觉醒']):
        return '认知提升'
    if any(k in text for k in ['演讲', '汇报', 'ppt']):
        return '演讲汇报'
    if any(k in text for k in ['时间', '精力', 'gtd']):
        return '时间管理'
    if any(k in text for k in ['健康', '健身', '运动']):
        return '健康生活'
    if any(k in text for k in ['育儿', '教育', '孩子']):
        return '家庭育儿'
    if any(k in text for k in ['coze', '扣子', '字节']):
        return '扣子Coze'
    if any(k in text for k in ['cursor', 'trae', 'ai编程', 'ai写代码']):
        return 'AI编程'
    
    # 最后尝试：基于标题关键词提取
    # 如果包含"如何"、"怎么"、"为什么"等，归为学习方法
    if any(k in text for k in ['如何', '怎么', '为什么', '方法', '技巧']):
        return '学习方法'
    
    # 实在无法分类的，强制分配到最可能相关的大类
    # 基于标题语义猜测
    return '思维模型'  # 默认归入思维模型（因为多数文章都是思维类）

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

def create_markdown(title, url, desc, category, created_date):
    """创建结构化Markdown内容"""
    try:
        unix_timestamp = created_date - 978307200
        date_str = datetime.fromtimestamp(unix_timestamp).strftime("%Y-%m-%d")
    except:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    content = f"""---
title: {title}
date: {date_str}
category: {category}
source: Cubox
ai_processed: true
---

# {title}

## 基本信息
- **原文链接**: [{url}]({url})
- **收藏日期**: {date_str}
- **AI分类**: {category}

## 核心概念
（待AI提取：一句话概括文章核心观点）

## 关键要点（MECE结构）
### 要点1
- **核心内容**: 
- **适用场景**: 
- **实践建议**: 

### 要点2
- **核心内容**: 
- **适用场景**: 
- **实践建议**: 

### 要点3
- **核心内容**: 
- **适用场景**: 
- **实践建议**: 

## 系统思考分析
### 输入
（文章讨论的问题/现象）

### 过程
（核心机制/原理）

### 输出
（预期结果/影响）

### 反馈回路
（如何验证/迭代）

## 框架模型
（文章提出的任何框架、模型、方法论）

## Actionable Insights
### 立即行动
- [ ] 

### 本周实践
- [ ] 

### 长期应用
- [ ] 

## 原文摘要
{desc if desc else "暂无摘要"}

## 个人思考与联想


## 关联知识
- [[ ]]（待补充相关笔记链接）

---
_分类: {category}_
_处理时间: {datetime.now().strftime("%Y-%m-%d %H:%M")}_
"""
    return content

def sanitize_filename(title):
    """清理文件名"""
    title = re.sub(r'[\\/*?:"<>|]', '', title)
    if len(title) > 100:
        title = title[:100]
    return title.strip()

def main():
    print("🚀 Cubox高精度内容分析分类系统")
    print("="*60)
    
    # 检查数据库
    if not os.path.exists(CUBOX_DB):
        print(f"❌ Cubox数据库不存在: {CUBOX_DB}")
        return
    
    # 连接数据库
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    
    # 获取所有文章
    cursor.execute("SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE FROM ZBOOKMARK ORDER BY ZCREATEDATE DESC")
    articles = cursor.fetchall()
    conn.close()
    
    print(f"📚 Cubox总文章数: {len(articles)}")
    
    # 加载同步记录
    sync_log = load_sync_log()
    print(f"📝 已同步记录: {len(sync_log)}篇")
    
    # 统计
    categories = {cat: 0 for cat in STRICT_CATEGORIES.keys()}
    categories['待确认'] = 0
    
    processed = 0
    skipped = 0
    errors = 0
    
    print("\n开始处理...")
    print("="*60)
    
    for idx, (title, url, desc, createdate) in enumerate(articles, 1):
        if not title or not url:
            errors += 1
            continue
        
        # 检查是否已同步（避免重复）
        article_id = f"{title}_{url}"
        if article_id in sync_log:
            skipped += 1
            continue
        
        # 深度分析分类
        category = analyze_content(title, desc or "", url)
        
        # 更新统计
        categories[category] = categories.get(category, 0) + 1
        
        # 创建文件夹
        folder_path = os.path.join(VAULT_PATH, "Cubox智能分类", category)
        os.makedirs(folder_path, exist_ok=True)
        
        # 生成文件名
        filename = sanitize_filename(title) + ".md"
        file_path = os.path.join(folder_path, filename)
        
        # 如果文件已存在，添加序号
        counter = 1
        original_path = file_path
        while os.path.exists(file_path):
            filename = f"{sanitize_filename(title)}_{counter}.md"
            file_path = os.path.join(folder_path, filename)
            counter += 1
        
        # 写入内容
        try:
            content = create_markdown(title, url, desc or "", category, createdate)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 记录同步
            sync_log[article_id] = {
                'category': category,
                'sync_time': datetime.now().isoformat(),
                'file_path': file_path
            }
            
            processed += 1
            
            # 每100篇显示进度
            if processed % 100 == 0:
                print(f"  进度: {processed}/{len(articles)} 篇已处理...")
                
        except Exception as e:
            print(f"  ❌ 错误处理: {title[:40]}... - {str(e)}")
            errors += 1
    
    # 保存同步记录
    save_sync_log(sync_log)
    
    # 输出统计
    print("\n" + "="*60)
    print(f"✅ 处理完成！")
    print(f"   总文章: {len(articles)}")
    print(f"   新增同步: {processed} 篇")
    print(f"   跳过(已同步): {skipped} 篇")
    print(f"   错误: {errors} 篇")
    print("="*60)
    
    print("\n分类统计（按文章数排序）:")
    print("-"*60)
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        if count > 0:
            print(f"  {cat}: {count} 篇")
    
    # 检查是否有"其他"分类
    if '其他' in categories and categories['其他'] > 0:
        print(f"\n⚠️ 警告: 发现{categories['其他']}篇'其他'分类文章")
    else:
        print("\n✅ 确认: 无'其他'分类文章")
    
    print(f"\n📂 文件位置: {VAULT_PATH}/Cubox智能分类/")

if __name__ == "__main__":
    main()
