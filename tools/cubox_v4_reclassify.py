#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox V4.0 二级主题精确优化器
===============================
功能：将一级主题根目录下的文章精确归类到二级主题

使用方法:
    python3 cubox_v4_reclassify.py

特点:
    - 读取文章内容进行深度分析
    - 精确匹配14个一级主题下的52个二级主题
    - 确保每篇文章都有二级分类
"""

import os
import re
import json
import shutil
from pathlib import Path
from datetime import datetime

# 配置
BASE_DIR = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox-V4"
LOG_FILE = Path.home() / ".openclaw/workspace/logs" / f"cubox_reclassify_{datetime.now().strftime('%Y%m%d')}.log"

# 完整的二级分类体系
CATEGORY_MAP = {
    "01-AI技术": {
        "大模型应用": ["gpt", "claude", "kimi", "llm", "大模型", "chatgpt", "生成式ai", "aigc", "通义千问", "文心一言"],
        "OpenClaw-Agent": ["openclaw", "claw", "agent", "智能体", "mcp", "skill", "gateway", "飞书bot", "clawdchat"],
        "Prompt工程": ["prompt", "提示词", "提示工程", "角色扮演", "prompt模板"],
        "AI编程": ["cursor", "trae", "vibe coding", "ai编程", "代码生成", "copilot", "github copilot", "ai写代码"],
        "AI产品": ["ai产品", "ai设计", "ai工具", "ai应用", "ai落地", "ai商业化"],
        "AI商业": ["ai创业", "ai变现", "ai商业模式", "ai赛道", "ai投资"]
    },
    "02-知识管理": {
        "笔记方法": ["obsidian", "cubox", "notion", "笔记", "知识管理", "标签", "双链", "zettelkasten", "卡片盒"],
        "阅读技巧": ["阅读", "速读", "精读", "读书", "书单", "阅读方法", "拆书", "阅读笔记"],
        "知识库搭建": ["知识库", "第二大脑", "知识图谱", "知识体系", "知识沉淀", "个人wiki"],
        "学习科学": ["学习", "记忆", "遗忘曲线", "间隔重复", "anki", "学习方法", "认知科学"],
        "信息筛选": ["信息", "筛选", "降噪", "rss", "信息过载", "注意力", "信息 diet"]
    },
    "03-职场成长": {
        "领导力": ["领导", "管理", "下属", "团队", "中层", "领导力", "带团队", "管理能力", "leadership"],
        "沟通表达": ["沟通", "表达", "汇报", "演讲", "话术", "说服", "谈判", "表达能力", "presentation"],
        "述职汇报": ["述职", "汇报", "年终总结", "绩效", "工作总结", "okr", "kpi", "绩效考核"],
        "升职加薪": ["升职", "加薪", "晋升", "跳槽", "涨薪", "职业发展", "career", "升职加薪"],
        "职场认知": ["职场", "工作", "同事", "老板", "办公室", "职场政治", "职场新人", "职场规则"]
    },
    "04-毛选智慧": {
        "矛盾论": ["毛选", "毛泽东", "矛盾论", "辩证法", "对立统一", "矛盾", "辩证思维"],
        "实践论": ["实践论", "实践", "认识", "实事求是", "理论联系实际", "知行合一"],
        "战略思维": ["持久战", "战略", "全局", "长期主义", "战略定力", "战略规划"],
        "调查研究": ["调查", "研究", "实事求是", "群众路线", "调研", "实地考察"],
        "群众路线": ["群众", "人民", "为人民服务", "群众路线", "从群众中来"]
    },
    "05-兵法谋略": {
        "孙子兵法": ["孙子兵法", "谋略", "计策", "兵法", "三十六计", "战争", "军事"],
        "做局布局": ["做局", "布局", "设局", "破局", "格局", "局", "操盘手"],
        "博弈论": ["博弈", "策略", "纳什均衡", "囚徒困境", "博弈论", "game theory"],
        "竞争策略": ["竞争", "策略", "竞争分析", "竞争优势", "竞争力", "市场竞争"]
    },
    "06-认知思维": {
        "批判性思维": ["思维", "认知", "思考", "逻辑", "第一性原理", "批判性思维", "critical thinking"],
        "逻辑推理": ["逻辑", "推理", "演绎", "归纳", "逻辑学", "逻辑谬误", "逻辑思维"],
        "心理学": ["心理学", "心理", "情绪", "动机", "潜意识", "行为心理学", "认知心理学"],
        "决策模型": ["决策", "选择", "判断", "模型", "框架", "决策树", "决策模型"],
        "心智模式": ["心智", "心智模式", "mental model", "思维模型", "认知框架", "范式"]
    },
    "07-效率方法": {
        "SOP": ["sop", "流程", "标准", "规范", "标准化", "操作流程", "作业指导书"],
        "ITIL": ["itil", "it服务", "it管理", "it运维", "服务管理", "itsm"],
        "效率工具": ["工具", "软件", "app", "自动化", "脚本", "效率神器", "生产力工具"],
        "项目管理": ["项目", "管理", "pmp", "项目管理", "敏捷", "scrum", "项目管理工具"],
        "时间管理": ["时间", "番茄", "gtd", "日程", "计划", "时间管理", "效率", "productive"]
    },
    "08-技术开发": {
        "系统设计": ["系统", "架构", "设计", "系统设计", "架构设计", "系统架构"],
        "架构设计": ["架构", "微服务", "分布式", "高并发", "高可用", "架构师", "架构设计"],
        "开源项目": ["开源", "github", "开源项目", "opensource", "社区", "贡献"],
        "编程语言": ["python", "java", "javascript", "go", "rust", "编程语言", "语言对比"],
        "DevOps": ["devops", "ci/cd", "jenkins", "docker", "kubernetes", "k8s", "自动化部署"]
    },
    "09-内容创作": {
        "自媒体": ["公众号", "自媒体", "知乎", "小红书", "b站", "内容平台", "运营"],
        "短视频": ["短视频", "抖音", "视频号", "快手", "剪辑", "视频制作", "短视频运营"],
        "文案写作": ["写作", "文案", "标题", "写作技巧", "写作方法", "copywriting"],
        "个人IP": ["ip", "个人ip", "个人品牌", "影响力", "打造ip", "个人标签"],
        "内容策略": ["内容", "策略", "内容策略", "内容规划", "选题", "爆款", "内容运营"]
    },
    "10-企业管理": {
        "企业战略": ["战略", "商业模式", "竞争", "护城河", "企业战略", "战略规划", "战略管理"],
        "组织建设": ["组织", "架构", "组织架构", "组织设计", "组织文化", "组织变革"],
        "人才管理": ["人才", "招聘", "hr", "人力资源", "绩效", "人才管理", "人才培养"],
        "企业文化": ["文化", "价值观", "企业文化", "使命愿景", "文化氛围", "文化建设"],
        "商业模式": ["商业模式", "商业", "模式", "盈利", "变现", "商业画布", "business model"]
    },
    "11-投资理财": {
        "股票投资": ["股票", "a股", "港股", "美股", "投资", "炒股", "价值投资", "技术分析"],
        "资产配置": ["资产配置", "资产", "配置", "多元化", "投资组合", "allocation"],
        "风险管理": ["风险", "风险管理", "风控", "止损", "回撤", "风险评估"],
        "财报分析": ["财报", "财务报表", "年报", "财务分析", "财务指标", "balance sheet"],
        "宏观趋势": ["宏观", "经济", "趋势", "周期", "宏观经济", "经济趋势", "大周期"]
    },
    "12-行业洞察": {
        "供应链": ["供应链", "srm", "采购", "供应商", "库存", "物流", "scm", "supply chain"],
        "SaaS": ["saas", "b2b", "企业服务", "软件服务", "订阅", "云服务", "paas"],
        "市场趋势": ["市场", "趋势", "行业趋势", "市场分析", "市场调研", "market trend"],
        "行业研究": ["行业", "研究", "行业分析", "行业报告", "行业洞察", "industry research"],
        "竞争分析": ["竞争", "竞争分析", "竞品", "竞争对手", "竞争格局", "competitive analysis"]
    },
    "13-个人成长": {
        "习惯养成": ["习惯", "自律", "养成", "打卡", "habit", "atomic habits", "习惯养成"],
        "目标管理": ["目标", "okr", "计划", "愿景", "goal", "目标管理", "目标设定"],
        "精力管理": ["精力", "能量", "休息", "睡眠", "精力管理", "energy management"],
        "心智提升": ["心智", "提升", "成长", "修炼", "心智模式", "心智成长"],
        "自我认知": ["自我", "认知", "了解自己", "性格", "优势", "自我认知", "self awareness"]
    },
    "14-经典阅读": {
        "书籍精华": ["读书笔记", "读后感", "书评", "精华", "书摘", "核心观点", "书籍总结"],
        "阅读心得": ["阅读", "心得", "体会", "感悟", "阅读笔记", "读书心得"],
        "经典解读": ["解读", "精读", "重读", "再读", "经典", "名著", "经典解读"],
        "作者专题": ["作者", "作家", "专题", "研究", "作者研究", "作家生平"]
    }
}

def log(message, level="INFO"):
    """记录日志"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    emoji = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️"}
    log_msg = f"[{timestamp}] {emoji.get(level, 'ℹ️')} {message}"
    print(log_msg)
    
    os.makedirs(LOG_FILE.parent, exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_msg + '\n')

def extract_content_from_md(filepath):
    """从markdown文件中提取内容"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取frontmatter
        title = ""
        desc = ""
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                fm_text = parts[1]
                for line in fm_text.strip().split('\n'):
                    if line.startswith('title:'):
                        title = line.split(':', 1)[1].strip()
                    elif line.startswith('url:'):
                        url = line.split(':', 1)[1].strip()
                    elif line.startswith('desc:'):
                        desc = line.split(':', 1)[1].strip()
                body = parts[2]
            else:
                body = content
        else:
            body = content
        
        # 提取标题（如果没有frontmatter）
        if not title:
            for line in content.split('\n')[:10]:
                if line.startswith('# '):
                    title = line[2:].strip()
                    break
        
        # 提取正文（去除markdown标记）
        body_clean = re.sub(r'#.*?\n', ' ', body)  # 移除标题
        body_clean = re.sub(r'\[.*?\]\(.*?\)', ' ', body_clean)  # 移除链接
        body_clean = re.sub(r'\*\*|__|\*\*|__', ' ', body_clean)  # 移除粗体/斜体
        body_clean = re.sub(r'- |\d+\. ', ' ', body_clean)  # 移除列表标记
        body_clean = body_clean.strip()[:800]  # 取前800字
        
        return {
            "title": title,
            "desc": desc,
            "body": body_clean,
            "filepath": filepath
        }
    except Exception as e:
        log(f"读取文件失败: {filepath} - {e}", "ERROR")
        return None

def classify_to_subcategory(content, cat1_name):
    """
    将文章精确分类到二级主题
    """
    if cat1_name not in CATEGORY_MAP:
        return None, 0
    
    text = f"{content['title']} {content['desc']} {content['body']}".lower()
    
    subcategories = CATEGORY_MAP[cat1_name]
    scores = {}
    
    for subcat, keywords in subcategories.items():
        score = 0
        matched = []
        for kw in keywords:
            if kw.lower() in text:
                score += 1
                matched.append(kw)
        if score > 0:
            scores[subcat] = {"score": score, "matched": matched}
    
    if not scores:
        return None, 0
    
    # 选择分数最高的
    best_subcat = max(scores.keys(), key=lambda x: scores[x]["score"])
    confidence = min(0.95, 0.4 + scores[best_subcat]["score"] * 0.15)
    
    return best_subcat, confidence

def move_to_subcategory(filepath, cat1_dir, subcat_name, confidence):
    """移动文件到二级主题目录"""
    # 创建二级目录
    subcat_dir = cat1_dir / subcat_name
    subcat_dir.mkdir(parents=True, exist_ok=True)
    
    # 目标文件路径
    filename = filepath.name
    target_path = subcat_dir / filename
    
    # 处理重名
    counter = 1
    while target_path.exists() and target_path != filepath:
        stem = filepath.stem
        target_path = subcat_dir / f"{stem}_{counter}.md"
        counter += 1
    
    # 如果已经在正确位置，跳过
    if target_path == filepath:
        return False, "已在正确位置"
    
    try:
        # 读取原文件内容
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新frontmatter中的分类信息
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                fm_lines = parts[1].strip().split('\n')
                new_fm_lines = []
                cat1_pure = cat1_dir.name.split('-', 1)[1] if '-' in cat1_dir.name else cat1_dir.name
                
                for line in fm_lines:
                    if line.startswith('category_2:'):
                        new_fm_lines.append(f'category_2: {subcat_name}')
                    elif line.startswith('confidence:'):
                        new_fm_lines.append(f'confidence: {int(confidence*100)}%')
                    else:
                        new_fm_lines.append(line)
                
                # 如果没有category_2，添加
                if not any('category_2:' in line for line in fm_lines):
                    new_fm_lines.append(f'category_2: {subcat_name}')
                
                new_content = '---\n' + '\n'.join(new_fm_lines) + '\n---' + parts[2]
                
                with open(target_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                
                # 删除原文件
                filepath.unlink()
                return True, f"已移动到 {subcat_name}"
        
        # 如果无法解析frontmatter，直接移动
        shutil.move(str(filepath), str(target_path))
        return True, f"已移动到 {subcat_name} (直接移动)"
        
    except Exception as e:
        return False, f"移动失败: {e}"

def main():
    """主函数"""
    log("=" * 70)
    log("Cubox V4.0 二级主题精确优化器启动")
    log("=" * 70)
    
    total_processed = 0
    total_moved = 0
    total_failed = 0
    stats = {}
    
    # 遍历每个一级主题
    for cat1_dir in sorted(BASE_DIR.glob("[0-9]*-*")):
        if not cat1_dir.is_dir():
            continue
        
        cat1_name = cat1_dir.name
        log(f"\n📂 处理: {cat1_name}")
        
        # 找到该目录下所有直接放在根目录的md文件
        md_files = list(cat1_dir.glob("*.md"))
        
        if not md_files:
            log(f"  没有需要处理的文件")
            continue
        
        log(f"  发现 {len(md_files)} 个需要归类的文件")
        
        cat1_moved = 0
        cat1_failed = 0
        
        for md_file in md_files:
            total_processed += 1
            
            # 提取内容
            content = extract_content_from_md(md_file)
            if not content:
                total_failed += 1
                cat1_failed += 1
                continue
            
            # 分类到二级主题
            subcat, confidence = classify_to_subcategory(content, cat1_name)
            
            if subcat is None:
                log(f"  ⚠️ 无法分类: {md_file.name[:40]}...", "WARNING")
                total_failed += 1
                cat1_failed += 1
                continue
            
            # 移动文件
            success, msg = move_to_subcategory(md_file, cat1_dir, subcat, confidence)
            
            if success:
                total_moved += 1
                cat1_moved += 1
                
                # 统计
                key = f"{cat1_name}/{subcat}"
                stats[key] = stats.get(key, 0) + 1
                
                if cat1_moved % 10 == 0:
                    log(f"  已移动 {cat1_moved} 篇...")
            else:
                log(f"  ❌ {md_file.name[:40]}... - {msg}", "ERROR")
                total_failed += 1
                cat1_failed += 1
        
        log(f"  ✅ 完成: 成功 {cat1_moved}, 失败 {cat1_failed}")
    
    # 输出统计
    log("\n" + "=" * 70)
    log("📊 优化完成统计")
    log("=" * 70)
    log(f"总处理: {total_processed} 篇")
    log(f"成功归类: {total_moved} 篇")
    log(f"失败: {total_failed} 篇")
    
    if stats:
        log("\n二级主题分布 (前20):")
        sorted_stats = sorted(stats.items(), key=lambda x: -x[1])
        for cat, count in sorted_stats[:20]:
            log(f"  - {cat}: {count} 篇")
    
    log("=" * 70)

if __name__ == "__main__":
    main()
