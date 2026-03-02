#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 到 Obsidian 完整迁移脚本
获取所有历史文章（不是只获取今天的）
"""

import sqlite3
import os
import re
from datetime import datetime

# 配置
CUBOX_DB = os.path.expanduser("~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite")
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入/🤖 智能分类"

# 分类规则 - 按优先级排序
CATEGORY_RULES = [
    # OpenClaw 相关（高优先级）
    (['openclaw', 'open claw', 'clawdbot', 'mcp', 'skill', 'gateway', 'telegram', 
      'ai agent', 'agent团队', '智能体', 'multi-agent', '飞书bot', 'aiops'], '⚡ OpenClaw'),
    
    # 扣子 Coze
    (['coze', '扣子', 'seedance', '豆包', '字节', '即梦'], '🤖 扣子Coze'),
    
    # 孙子兵法
    (['孙子兵法', '守势', '蓄势', '破势', '六势', '兵者', '诡道', '三十六计'], '📗 孙子兵法'),
    
    # 毛选
    (['毛选', '矛盾论', '实践论', '论持久战', '持久战', '矛盾', 
      '战略思维', '全局观', '博弈智慧', '游击战'], '📕 毛选与战略'),
    
    # 资治通鉴
    (['资治通鉴', '张良', '权力', '帝王术'], '📜 资治通鉴与历史'),
    
    # 鬼谷子/谋略/布局
    (['鬼谷子', '谋略', '做局', '识局', '破局', '纵横', '捭阖', 
      '借势', '布局', '权术'], '🎭 谋略与权术'),
    
    # 沟通/人性
    (['沟通', '非暴力沟通', '好好说话', '话术', '拿捏', '求人办事', 
      '滋养你的人', '分寸感', '人际', '纳入决策'], '💬 人性与沟通'),
    
    # 认知/心理/思维方式
    (['认知', '认知觉醒', '自控力', '心理学', '性缘脑', '事缘脑', 
      '灰度决策', '金字塔', '内卷', '阶级', '六度', '深度思考', 
      '纳瓦尔', '思考致富', '富人的习惯'], '🧠 认知与心理'),
    
    # 系统思维
    (['系统思维', '结构化思维', '框架思维', '体系化', '结构生成'], '🌐 系统思维'),
    
    # 逻辑思维/分析
    (['逻辑思维', '思考框架', '二阶思维', '奥卡姆剃刀', 
      '概率思维', '分析事物', '视角', '费马帕斯卡'], '🎯 逻辑思维'),
    
    # 底层逻辑
    (['底层逻辑', '本质', '第一性原理'], '🔍 底层逻辑'),
    
    # 编程开发
    (['python', 'claude code', 'ai编程', 'trae', 'github', '代码', 
      '小程序', 'ui设计', 'ollama', 'api key', '编程'], '💻 编程开发'),
    
    # AI 大模型
    (['ai大模型', 'llm', 'gpt', 'claude', 'kimi', '千问', 'qwen',
      'notebooklm', 'rag', 'chatdev', '上下文工程', 'openai'], '🤖 AI与大模型'),
    
    # 创业商业/致富
    (['创业', '赚钱', '副业', '商业思维', '稻盛和夫', '干法', 
      '富人', '思考致富', '颠覆与重构', 'ipd', '资源池化', 
      '现金流', '杠杆', '第二曲线'], '🚀 创业与商业'),
    
    # 学习阅读
    (['如何阅读', '学习方法', '高效学习', '读书', '阅读', 
      '像马一样思考', '学习sop'], '📖 学习与阅读'),
    
    # 书籍推荐
    (['《', '读后感', '本书', '第.*本', '读书偷智'], '📚 书籍推荐'),
    
    # 职场管理/复盘
    (['职场', '管理', '领导力', '向上管理', '团队', 'hr', '麦肯锡', 
      '述职', '授权', 'ceo', '人生规划', '人生重构', '老板', 
      '救火队长', '架构师', '复盘', '年终总结', '沐尘100'], '💼 职场与管理'),
    
    # 组织与HR
    (['组织', 'hr', '人才', '招聘', '绩效'], '🏢 组织与HR'),
    
    # 供应链
    (['供应链', 'srm', '供应商', '华为供应链', '京东供应链', 
      '美的供应链', '采购'], '📦 供应链'),
    
    # 流程管理
    (['流程', '华为流程', '美的流程', '流程铁三角', 
      '流程绩效', '流程优化', '闭环', 'sop'], '⚙️ 流程管理'),
    
    # 汇报演示
    (['ppt', '汇报', '述职报告', '信息图', '演示'], '📊 汇报与演示'),
    
    # Obsidian/笔记
    (['obsidian', '笔记系统', '知识库'], '📝 Obsidian与笔记'),
    
    # NAS与工具
    (['n8n', 'github项目', '工具', 'nas', 'home lab'], '🖥️ NAS与工具'),
    
    # 产品与运营
    (['产品', '运营', '需求', '增长', '数据分析', '用户'], '📱 产品与运营'),
]

def classify_article(title, desc):
    """根据标题和描述分类文章"""
    text = (title + " " + (desc or "")).lower()
    
    for keywords, category in CATEGORY_RULES:
        for keyword in keywords:
            if keyword.lower() in text:
                return category
    
    return '📄 其他文章'

def sanitize_filename(title):
    """清理文件名"""
    title = re.sub(r'[\\/*?:"<>|]', '', title)
    if len(title) > 80:
        title = title[:80]
    return title.strip()

def create_markdown(title, url, desc, category, created_date):
    """创建 Markdown 内容"""
    # CoreData时间戳转换: Unix时间戳 + 978307200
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
    # 检查数据库是否存在
    if not os.path.exists(CUBOX_DB):
        print(f"❌ Cubox数据库不存在: {CUBOX_DB}")
        return 0
    
    # 连接数据库
    conn = sqlite3.connect(CUBOX_DB)
    cursor = conn.cursor()
    
    # 查询所有文章（不是只查今天的）
    cursor.execute("""
        SELECT ZTITLE, ZURL, ZDESC, ZCREATEDATE 
        FROM ZBOOKMARK 
        ORDER BY ZCREATEDATE DESC
    """)
    
    articles = cursor.fetchall()
    conn.close()
    
    if not articles:
        print("📭 没有找到任何文章")
        return 0
    
    print(f"📚 找到 {len(articles)} 篇文章（全部历史文章）")
    print("="*60)
    
    stats = {}
    migrated = 0
    skipped = 0
    
    for title, url, desc, createdate in articles:
        if not title or not url:
            skipped += 1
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
            skipped += 1
            continue
        
        # 写入文件
        content = create_markdown(title, url, desc or "", category, createdate)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        migrated += 1
        
        # 每100篇显示进度
        if migrated % 100 == 0:
            print(f"  进度: {migrated}/{len(articles)} 篇已处理...")
    
    # 输出统计
    print("\n" + "="*60)
    print(f"✅ 迁移完成！")
    print(f"   总文章数: {len(articles)}")
    print(f"   新增: {migrated} 篇")
    print(f"   跳过(已存在): {skipped} 篇")
    print("="*60)
    print("\n分类统计:")
    for cat, count in sorted(stats.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count} 篇")
    
    return migrated

if __name__ == "__main__":
    main()
