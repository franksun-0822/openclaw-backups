#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 待复核文章 - 最终人工辅助分类
=====================================
针对剩余的293篇文章，基于标题进行更宽松的匹配
"""

import os
import re
import shutil
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox-V4"
REVIEW_DIR = BASE_DIR / "00-待复核"

# 宽松匹配规则（针对剩余文章）
FINAL_RULES = [
    # 知识管理相关
    ("02-知识管理", "笔记方法", ["输入系统", "知识体系", "知识网络", "知识管理", "笔记", "标签", "卡片", "zettelkasten"]),
    ("02-知识管理", "阅读技巧", ["图书", "电子书", "阅读", "读书", "书单", "看书"]),
    
    # AI相关
    ("01-AI技术", "大模型应用", ["ai", "人工智能", "大模型", "gpt", "claude", "llm", "去ai味", "ai味", "ai进化", "ai基建", "ai系统", "ai办公", "指挥ai"]),
    ("01-AI技术", "OpenClaw-Agent", ["agent", "智能体", "ai系统", "搭建ai", "ai知识库", "notebook", "coze", "扣子"]),
    ("01-AI技术", "AI产品", ["ai设计", "ui设计", "pencil", "ai工具", "ai应用"]),
    
    # 职场/成长
    ("03-职场成长", "职场认知", ["职场", "工作", "同事", "老板", "办公室", "打工人"]),
    ("03-职场成长", "升职加薪", ["提拔", "升职", "晋升", "加薪", "职场进阶"]),
    
    # 思维/认知
    ("06-认知思维", "批判性思维", ["思维", "认知", "思考", "逻辑", "看透", "本质", "理解"]),
    ("06-认知思维", "决策模型", ["决策", "选择", "判断", "模型", "框架", "系统"]),
    
    # 个人成长
    ("13-个人成长", "个人成长", ["成长", "提升", "自我", "人生", "进阶", "突破", "蜕变", "逆袭"]),
    ("13-个人成长", "习惯养成", ["习惯", "自律", "养成", "打卡"]),
    
    # 兵法/谋略
    ("05-兵法谋略", "孙子兵法", ["兵法", "谋略", "计策", "战术", "战略"]),
    ("05-兵法谋略", "做局布局", ["局", "布局", "做局", "破局", "格局"]),
    
    # 效率/工具
    ("07-效率方法", "效率工具", ["工具", "软件", "app", "mac", "windows", "linux", "微信多开", "better", "shot", "截图"]),
    ("07-效率方法", "SOP", ["流程", "sop", "标准", "规范", "体系", "系统搭建"]),
    
    # 技术开发
    ("08-技术开发", "基础设施", ["nas", "服务器", "群晖", "飞牛", "omnibox", "calibre", "部署", "安装"]),
    ("08-技术开发", "编程语言", ["python", "java", "javascript", "node", "js", "小程序", "开发"]),
    ("08-技术开发", "系统设计", ["架构", "系统设计", "技术架构", "ui设计", "产品设计"]),
    
    # 内容创作
    ("09-内容创作", "自媒体", ["自媒体", "公众号", "个人ip", "ip打造", "内容创作"]),
    ("09-内容创作", "短视频", ["短视频", "抖音", "视频号", "seedance", "视频制作"]),
    
    # 行业洞察
    ("12-行业洞察", "行业研究", ["行业", "趋势", "周期", "康波周期", "财富拐点", "2026", "未来"]),
    ("12-行业洞察", "供应链", ["供应链", "apqp", "采购", "供应商", "质量管理"]),
    
    # 投资理财
    ("11-投资理财", "赚钱思维", ["赚钱", "搞钱", "副业", "变现", "发财", "财富", "收入"]),
    ("11-投资理财", "股票投资", ["股票", "投资", "股市", "a股", "港股", "美股"]),
    
    # 企业管理
    ("10-企业管理", "企业战略", ["战略", "商业模式", "企业", "公司", "业务"]),
    ("10-企业管理", "组织建设", ["组织", "架构", "团队", "管理", "体系建设"]),
    
    # 经典阅读
    ("14-经典阅读", "书籍精华", ["书", "图书", "阅读", "笔记", "读后感", "书评", "推荐"]),
]

def classify_loose(title):
    """宽松分类"""
    title_lower = title.lower()
    
    for cat1, cat2, keywords in FINAL_RULES:
        for kw in keywords:
            if kw in title_lower:
                return cat1, cat2, kw
    
    return None, None, None

def move_file(filepath, cat1, cat2):
    """移动文件"""
    target_dir = BASE_DIR / cat1 / cat2
    target_dir.mkdir(parents=True, exist_ok=True)
    
    target_path = target_dir / filepath.name
    counter = 1
    while target_path.exists():
        target_path = target_dir / f"{filepath.stem}_{counter}.md"
        counter += 1
    
    try:
        shutil.move(str(filepath), str(target_path))
        return True
    except:
        return False

def main():
    print("=" * 70)
    print("最终宽松分类 - 处理剩余待复核文章")
    print("=" * 70)
    
    files = list(REVIEW_DIR.glob("*.md"))
    total = len(files)
    print(f"剩余 {total} 篇文章")
    print()
    
    moved = 0
    remaining = 0
    
    for filepath in files:
        title = filepath.stem
        cat1, cat2, matched = classify_loose(title)
        
        if cat1:
            if move_file(filepath, cat1, cat2):
                print(f"✅ {title[:60]}... → {cat1}/{cat2}")
                moved += 1
        else:
            remaining += 1
    
    print()
    print("=" * 70)
    print(f"成功归类: {moved} 篇")
    print(f"仍待复核: {remaining} 篇")
    print("=" * 70)

if __name__ == "__main__":
    main()
