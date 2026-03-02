#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重新分类 "其他文章" 文件夹中的笔记
"""

import os
import re
import shutil

# 基础配置
VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入/🤖 智能分类"
SOURCE_FOLDER = os.path.join(VAULT_PATH, "📄 其他文章")

# 更详细的分类规则（文件名+内容关键词）
CATEGORY_RULES = [
    # OpenClaw / Agent
    (['openclaw', 'open code', 'clawdbot', 'mcp', 'skill', 'gateway', 'telegram', 'ai agent', 'agent团队', '智能体', 'multi-agent'], '⚡ OpenClaw'),
    
    # 扣子 Coze
    (['coze', '扣子', 'seedance', '豆包', '字节'], '🤖 扣子Coze'),
    
    # 孙子兵法
    (['孙子兵法', '守势', '蓄势', '破势', '六势', '兵者', '诡道'], '📗 孙子兵法'),
    
    # 毛选
    (['毛选', '矛盾论', '实践论', '论持久战', '持久战', '矛盾', '战略思维', '全局观', '博弈智慧', '游击战'], '📕 毛选与战略'),
    
    # 资治通鉴
    (['资治通鉴', '张良', '权力', '帝王术'], '📜 资治通鉴与历史'),
    
    # 鬼谷子/谋略/布局
    (['鬼谷子', '谋略', '做局', '识局', '破局', '纵横', '捭阖', '借势', '布局', '权术'], '🎭 谋略与权术'),
    
    # 沟通/人性
    (['沟通', '非暴力沟通', '好好说话', '话术', '拿捏', '求人办事', '滋养你的人', '分寸感', '人际'], '💬 人性与沟通'),
    
    # 认知/心理/思维方式
    (['认知', '认知觉醒', '自控力', '心理学', '性缘脑', '事缘脑', '灰度决策', '金字塔', '内卷', '阶级', '纳瓦尔', '深度思考', '六度'], '🧠 认知与心理'),
    
    # 系统思维
    (['系统思维', '结构化思维', '框架思维', '体系化'], '🌐 系统思维'),
    
    # 逻辑思维/分析
    (['逻辑思维', '思考框架', '二阶思维', '奥卡姆剃刀', '概率思维', '分析事物', '视角'], '🎯 逻辑思维'),
    
    # 编程开发
    (['python', 'claude code', 'ai编程', 'trae', 'github', '代码', '小程序', 'ui设计', 'ollama', 'api key'], '💻 编程开发'),
    
    # AI 大模型
    (['ai大模型', 'llm', 'gpt', 'claude', 'kimi', '千问', 'notebooklm', 'rag', 'chatdev', '上下文工程'], '🤖 AI与大模型'),
    
    # 创业商业/致富
    (['创业', '赚钱', '副业', '商业思维', '稻盛和夫', '干法', '富人', '思考致富', '颠覆与重构', 'ipd', '资源池化', '现金流', '杠杆'], '🚀 创业与商业'),
    
    # 学习阅读
    (['如何阅读', '学习方法', '高效学习', '读书', '阅读', '读书偷智', '像马一样思考'], '📖 学习与阅读'),
    
    # 书籍推荐
    (['《', '读后感', '本书'], '📚 书籍推荐'),
    
    # 职场管理/复盘
    (['职场', '管理', '领导力', '向上管理', '团队', 'hr', '麦肯锡', '述职', '授权', 'ceo', '人生规划', '人生重构', '老板', '救火队长', '架构师', '复盘', '年终总结'], '💼 职场与管理'),
    
    # 供应链
    (['供应链', 'srm', '供应商', '华为供应链', '京东供应链', '美的供应链', '采购'], '📦 供应链'),
    
    # 流程管理
    (['流程', '华为流程', '美的流程', '流程铁三角', '流程绩效', '流程优化'], '⚙️ 流程管理'),
    
    # 汇报演示
    (['ppt', '汇报', '述职报告', '信息图'], '📊 汇报与演示'),
    
    # Obsidian/笔记
    (['obsidian', '笔记系统'], '📝 Obsidian与笔记'),
    
    # 工具
    (['n8n', 'github项目', '工具', 'nas'], '🖥️ NAS与工具'),
    
    # 产品运营
    (['产品', '运营', '需求', '增长', '数据分析'], '📱 产品与运营'),
]

def classify_by_title(title):
    """根据标题分类"""
    text = title.lower()
    
    for keywords, category in CATEGORY_RULES:
        for keyword in keywords:
            if keyword.lower() in text:
                return category
    
    return None  # 未找到匹配

def read_file_content(filepath):
    """读取文件内容"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except:
        return ""

def update_frontmatter(content, new_category):
    """更新 frontmatter 中的分类"""
    # 替换 category 行
    pattern = r'^category:.*$'
    replacement = f'category: {new_category}'
    return re.sub(pattern, replacement, content, flags=re.MULTILINE)

def main():
    # 获取所有 md 文件
    files = [f for f in os.listdir(SOURCE_FOLDER) if f.endswith('.md')]
    
    print(f"📄 其他文章中有 {len(files)} 个文件待分类")
    print("="*60)
    
    moved_count = 0
    skipped_count = 0
    
    for filename in files:
        filepath = os.path.join(SOURCE_FOLDER, filename)
        
        # 获取标题（去掉 .md 后缀）
        title = filename.replace('.md', '')
        
        # 尝试根据标题分类
        new_category = classify_by_title(title)
        
        if new_category:
            # 创建目标文件夹
            target_folder = os.path.join(VAULT_PATH, new_category)
            os.makedirs(target_folder, exist_ok=True)
            
            # 目标文件路径
            target_path = os.path.join(target_folder, filename)
            
            # 检查目标是否已存在
            if os.path.exists(target_path):
                print(f"  ⚠️ 已存在，跳过: {title[:50]}...")
                skipped_count += 1
                continue
            
            # 读取原文件内容
            content = read_file_content(filepath)
            
            # 更新 frontmatter
            if content:
                updated_content = update_frontmatter(content, new_category)
            else:
                updated_content = content
            
            # 写入新位置
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            
            # 删除原文件
            os.remove(filepath)
            
            print(f"  ✓ {new_category}: {title[:50]}...")
            moved_count += 1
        else:
            print(f"  ⏸️ 未分类: {title[:50]}...")
            skipped_count += 1
    
    print("="*60)
    print(f"完成！移动 {moved_count} 篇，保留 {skipped_count} 篇在「其他文章」")

if __name__ == "__main__":
    main()
