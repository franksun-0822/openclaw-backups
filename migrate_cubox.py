#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 文章自动分类迁移脚本
从 Cubox 数据库读取文章，按主题分类写入 Obsidian
"""

import sqlite3
import os
import re
from datetime import datetime
from urllib.parse import quote

# 基础配置
CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入/🤖 智能分类"

# 分类规则：关键词 -> 文件夹名
CATEGORY_RULES = [
    # OpenClaw 相关（最优先）
    (['openclaw', 'open claw', 'clawdbot', 'mcp', 'skill', '飞书', '飞书bot', 'telegram', 'ai agent', 'agent团队', '智能体', 'claude code', 'gateway', 'obsidian skill'], '⚡ OpenClaw'),
    
    # 扣子 Coze
    (['coze', '扣子', 'seedance', '豆包', '字节'], '🤖 扣子Coze'),
    
    # 孙子兵法
    (['孙子兵法', '守势', '蓄势', '破势', '六势', '兵者'], '📗 孙子兵法'),
    
    # 毛选
    (['毛选', '《矛盾论》', '《实践论》', '《论持久战》', '持久战', '矛盾', '战略思维', '全局观', '博弈智慧'], '📕 毛选与战略'),
    
    # 资治通鉴
    (['资治通鉴', '张良', '权力'], '📜 资治通鉴与历史'),
    
    # 鬼谷子/谋略
    (['鬼谷子', '谋略', '做局', '识局', '破局', '纵横', '捭阖', '借势', '布局'], '🎭 谋略与权术'),
    
    # 沟通/人性
    (['沟通', '非暴力沟通', '好好说话', '话术', '拿捏', '求人办事', '滋养你的人'], '💬 人性与沟通'),
    
    # 认知/心理
    (['认知', '认知觉醒', '《自控力》', '心理学', '性缘脑', '事缘脑', '费马帕斯卡', '灰度决策'], '🧠 认知与心理'),
    
    # 系统思维
    (['系统思维', '结构化思维', '框架思维'], '🌐 系统思维'),
    
    # 逻辑思维
    (['逻辑思维', '思考的框架', '二阶思维', '奥卡姆剃刀', '概率思维', '深度思考'], '🎯 逻辑思维'),
    
    # 编程开发
    (['python', 'claude code', 'ai编程', 'trae', 'github', '代码', '小程序', 'ui设计', 'ollama'], '💻 编程开发'),
    
    # AI 大模型
    (['ai', '大模型', 'llm', 'gpt', 'claude', 'kimi', '千问', 'notebooklm', 'rag', 'chatdev', 'multi-agent'], '🤖 AI与大模型'),
    
    # 创业商业
    (['创业', '赚钱', '副业', '商业思维', '稻盛和夫', '干法', '富人', '思考致富', '颠覆与重构', 'ipd'], '🚀 创业与商业'),
    
    # 学习阅读
    (['如何阅读', '学习方法', '高效学习', '读书', '阅读'], '📖 学习与阅读'),
    
    # 书籍推荐
    (['《', '读后感', '本书', '第.*本', '读书偷智'], '📚 书籍推荐'),
    
    # 职场管理
    (['职场', '管理', '领导力', '向上管理', '团队', 'hr', '麦肯锡', '述职', '授权', 'ceo', '人生规划', '人生重构'], '💼 职场与管理'),
    
    # 供应链
    (['供应链', 'srm', '供应商', '华为供应链', '京东供应链', '美的供应链'], '📦 供应链'),
    
    # 流程管理
    (['流程', '华为流程', '美的流程', '流程铁三角', '流程绩效'], '⚙️ 流程管理'),
    
    # 汇报演示
    (['ppt', '汇报', '述职报告', '信息图'], '📊 汇报与演示'),
    
    # Obsidian/笔记
    (['obsidian', '笔记'], '📝 Obsidian与笔记'),
    
    # 工具
    (['n8n', 'github项目', '工具', 'nas'], '🖥️ NAS与工具'),
    
    # 产品运营
    (['产品', '运营', '需求', '增长', '数据分析'], '📱 产品与运营'),
]

def classify_article(title, desc):
    """根据标题和描述分类文章"""
    text = (title + " " + desc).lower()
    
    for keywords, category in CATEGORY_RULES:
        for keyword in keywords:
            if keyword.lower() in text:
                return category
    
    return '📄 其他文章'

def sanitize_filename(title):
    """清理文件名"""
    # 移除非法字符
    title = re.sub(r'[\\/*?:"<>|]', '', title)
    # 限制长度
    if len(title) > 80:
        title = title[:80]
    return title.strip()

def create_markdown(title, url, desc, category):
    """创建 Markdown 内容"""
    today = datetime.now().strftime("%Y-%m-%d")
    
    content = f"""---
title: {title}
date: {today}
category: {category}
source: Cubox
---

# {title}

## 链接
[{url}]({url})

## 摘要
{desc if desc else "（暂无摘要）"}

## 笔记


## 行动项
- [ ] 

"""
    return content

def main():
    # 连接数据库
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    
    # 查询 2月18日之后的文章 (CoreData 时间戳: 792979200 = 2026-02-18 00:00:00)
    cursor.execute("""
        SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE 
        FROM ZBOOKMARK 
        WHERE ZCREATEDATE >= 792979200 
        ORDER BY ZCREATEDATE DESC
    """)
    
    articles = cursor.fetchall()
    conn.close()
    
    print(f"找到 {len(articles)} 篇文章需要迁移")
    
    stats = {}
    
    for title, url, desc, createdate in articles:
        if not title:
            continue
            
        # 分类
        category = classify_article(title, desc or "")
        
        # 更新统计
        stats[category] = stats.get(category, 0) + 1
        
        # 创建文件夹路径
        folder_path = os.path.join(VAULT_PATH, category)
        os.makedirs(folder_path, exist_ok=True)
        
        # 生成文件名
        filename = sanitize_filename(title) + ".md"
        file_path = os.path.join(folder_path, filename)
        
        # 检查是否已存在
        if os.path.exists(file_path):
            print(f"  跳过（已存在）: {title[:50]}...")
            continue
        
        # 写入文件
        content = create_markdown(title, url, desc or "", category)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"  ✓ {category}: {title[:50]}...")
    
    print("\n" + "="*50)
    print("迁移完成！分类统计：")
    print("="*50)
    for cat, count in sorted(stats.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count} 篇")

if __name__ == "__main__":
    main()
