#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动处理剩余未分类文章
"""

import os
import shutil
import re

VAULT_PATH = "/Users/sunhongliang/Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入/🤖 智能分类"
SOURCE_FOLDER = os.path.join(VAULT_PATH, "📄 其他文章")

# 手动映射：文件名关键词 -> 分类
MANUAL_MAPPING = {
    '真正的高手，都有布局能力': '🎭 谋略与权术',
    '哪些行为，会让你被越来越多的人主动纳入决策': '💬 人性与沟通',
    '【方法论】流程优化方法论': '⚙️ 流程管理',
    '灰度决策': '🧠 认知与心理',
    '读书偷智': '📚 书籍推荐',
    '39岁后四驱报警': '💼 职场与管理',
    '你最硬的后台': '💼 职场与管理',
    '思考致富': '🚀 创业与商业',
    '学哲学从不是装高深': '🧠 认知与心理',
    '为什么你学了那么多': '📖 学习与阅读',
    '从"完成"到"闭环"': '⚙️ 流程管理',
    '学习结构生成理论': '🌐 系统思维',
    '正月初二最扎心的清醒': '💼 职场与管理',
}

def update_frontmatter(content, new_category):
    """更新 frontmatter 中的分类"""
    # 替换 category 行
    pattern = r'^(category|"category"|自动分类):.*$'
    replacement = f'category: {new_category}'
    return re.sub(pattern, replacement, content, flags=re.MULTILINE)

def main():
    files = [f for f in os.listdir(SOURCE_FOLDER) if f.endswith('.md')]
    
    print(f"处理 {len(files)} 个剩余文件...")
    print("="*60)
    
    for filename in files:
        filepath = os.path.join(SOURCE_FOLDER, filename)
        
        # 查找匹配的分类
        new_category = None
        for keyword, category in MANUAL_MAPPING.items():
            if keyword in filename:
                new_category = category
                break
        
        if new_category:
            target_folder = os.path.join(VAULT_PATH, new_category)
            os.makedirs(target_folder, exist_ok=True)
            
            target_path = os.path.join(target_folder, filename)
            
            # 检查目标是否已存在
            if os.path.exists(target_path):
                print(f"  ⚠️ 已存在，删除重复: {filename[:50]}...")
                os.remove(filepath)
                continue
            
            # 读取并更新内容
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            updated_content = update_frontmatter(content, new_category)
            
            # 写入新位置
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            
            # 删除原文件
            os.remove(filepath)
            
            print(f"  ✓ {new_category}: {filename[:50]}...")
        else:
            print(f"  ⏸️ 保留: {filename[:50]}...")
    
    print("="*60)
    print("手动分类完成！")

if __name__ == "__main__":
    main()
