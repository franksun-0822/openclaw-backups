#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox 待复核文章 - 基于内容的深度分类器
==========================================
功能：读取文章完整内容，进行深度语义分析，精准归类
"""

import os
import re
import json
import shutil
from pathlib import Path
from datetime import datetime

# 配置
BASE_DIR = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox-V4"
REVIEW_DIR = BASE_DIR / "00-待复核"
LOG_FILE = Path.home() / ".openclaw/workspace/logs" / f"cubox_content_classifier_{datetime.now().strftime('%Y%m%d')}.log"

# 深度分类规则（基于内容语义）
CONTENT_RULES = [
    # ===== 01-AI技术 =====
    {
        "cat1": "01-AI技术", "cat2": "大模型应用",
        "keywords": ["gpt", "claude", "kimi", "llm", "大模型", "chatgpt", "生成式ai", "aigc", "百模大战", 
                    "模型训练", "微调", "fine-tuning", "prompt engineering", "提示工程", "langchain", "llama"],
        "content_patterns": ["大语言模型", "生成式AI", "对话模型", "模型能力", "AI生成", "模型对比"]
    },
    {
        "cat1": "01-AI技术", "cat2": "OpenClaw-Agent",
        "keywords": ["openclaw", "claw", "agent", "智能体", "mcp", "skill", "gateway", "飞书bot", 
                    "clawdchat", "扣子", "coze", "dify", "fastgpt", "bot", "机器人", "自动化流程", "workflow"],
        "content_patterns": ["智能体搭建", "AI助手", "自动化工作流", "扣子工作流", "Coze", "Agent开发"]
    },
    {
        "cat1": "01-AI技术", "cat2": "AI编程",
        "keywords": ["cursor", "trae", "vibe coding", "ai编程", "代码生成", "copilot", "github copilot", 
                    "ai写代码", "ai辅助编程", "代码补全", "cursor教程"],
        "content_patterns": ["AI写代码", "Cursor使用", "AI辅助开发", "代码生成工具", "编程助手"]
    },
    {
        "cat1": "01-AI技术", "cat2": "AI产品",
        "keywords": ["ai产品", "ai设计", "ai工具", "ai应用", "ai落地", "ai商业化", "ai功能", "产品化"],
        "content_patterns": ["AI产品设计", "AI功能落地", "AI应用案例", "AI产品化"]
    },
    
    # ===== 02-知识管理 =====
    {
        "cat1": "02-知识管理", "cat2": "笔记方法",
        "keywords": ["obsidian", "notion", "cubox", "笔记", "双链", "zettelkasten", "卡片盒", 
                    "笔记法", "知识管理工具", "第二大脑", "logseq", "roam research"],
        "content_patterns": ["笔记系统", "知识管理", "卡片笔记", "双链笔记", "Obsidian技巧", "Notion模板"]
    },
    {
        "cat1": "02-知识管理", "cat2": "阅读技巧",
        "keywords": ["阅读", "速读", "精读", "读书", "书单", "阅读方法", "拆书", "阅读笔记", 
                    "如何阅读", "阅读技巧", "阅读体系", "读书方法"],
        "content_patterns": ["阅读方法", "读书技巧", "如何读", "阅读体系", "读书笔记", "拆书方法"]
    },
    
    # ===== 03-职场成长 =====
    {
        "cat1": "03-职场成长", "cat2": "领导力",
        "keywords": ["领导", "管理", "下属", "团队", "中层", "领导力", "带团队", "管理能力", 
                    "leadership", "向上管理", "向下管理", "团队管理"],
        "content_patterns": ["团队管理", "领导力提升", "如何带团队", "管理技巧", "向上管理"]
    },
    {
        "cat1": "03-职场成长", "cat2": "沟通表达",
        "keywords": ["沟通", "表达", "汇报", "演讲", "话术", "说服", "谈判", "表达能力", 
                    "presentation", "说话技巧", "高情商", "人际沟通", "职场沟通"],
        "content_patterns": ["沟通技巧", "如何表达", "演讲能力", "汇报方法", "说话艺术"]
    },
    {
        "cat1": "03-职场成长", "cat2": "升职加薪",
        "keywords": ["升职", "加薪", "晋升", "跳槽", "涨薪", "职业发展", "career", 
                    "升职加薪", "职场进阶", "工资", "薪水", "待遇", "福利", "职级"],
        "content_patterns": ["如何升职", "加薪技巧", "职业发展", "跳槽建议", "薪资谈判"]
    },
    {
        "cat1": "03-职场成长", "cat2": "职场认知",
        "keywords": ["职场", "工作", "同事", "老板", "办公室", "职场政治", "职场新人", 
                    "职场规则", "职场经验", "打工人", "996", "加班", "工作方法"],
        "content_patterns": ["职场经验", "工作方法", "职场规则", "如何处理同事关系", "职场新人"]
    },
    
    # ===== 04-毛选智慧 =====
    {
        "cat1": "04-毛选智慧", "cat2": "矛盾论",
        "keywords": ["毛选", "毛泽东", "矛盾论", "辩证法", "对立统一", "矛盾", 
                    "辩证思维", "实践论", "论持久战", "战略问题", "调查研究"],
        "content_patterns": ["矛盾分析", "辩证法", "实践论", "毛选智慧", "毛泽东战略"]
    },
    
    # ===== 05-兵法谋略 =====
    {
        "cat1": "05-兵法谋略", "cat2": "孙子兵法",
        "keywords": ["孙子兵法", "谋略", "计策", "兵法", "三十六计", "战争", "军事", "谋略"],
        "content_patterns": ["孙子兵法", "谋略智慧", "兵法策略", "三十六计"]
    },
    {
        "cat1": "05-兵法谋略", "cat2": "做局布局",
        "keywords": ["做局", "布局", "设局", "破局", "格局", "局", "操盘手", "布局思维"],
        "content_patterns": ["布局思维", "做局方法", "破局策略", "格局观"]
    },
    
    # ===== 06-认知思维 =====
    {
        "cat1": "06-认知思维", "cat2": "批判性思维",
        "keywords": ["思维", "认知", "思考", "逻辑", "第一性原理", "批判性思维", 
                    "critical thinking", "独立思考", "深度思考", "思维模式"],
        "content_patterns": ["批判性思维", "独立思考", "深度思考", "思维模型", "认知升级"]
    },
    {
        "cat1": "06-认知思维", "cat2": "心理学",
        "keywords": ["心理学", "心理", "情绪", "动机", "潜意识", "行为心理学", 
                    "认知心理学", "社会心理学", "心理机制"],
        "content_patterns": ["心理学原理", "情绪管理", "心理机制", "行为分析"]
    },
    {
        "cat1": "06-认知思维", "cat2": "决策模型",
        "keywords": ["决策", "选择", "判断", "模型", "框架", "决策树", "决策模型", 
                    "如何决策", "决策方法", "决策技巧", "思维框架"],
        "content_patterns": ["决策方法", "决策框架", "如何选择", "判断模型", "决策技巧"]
    },
    
    # ===== 07-效率方法 =====
    {
        "cat1": "07-效率方法", "cat2": "SOP",
        "keywords": ["sop", "流程", "标准", "规范", "标准化", "操作流程", 
                    "作业指导书", "流程优化", "流程设计", "标准化流程"],
        "content_patterns": ["SOP设计", "流程标准化", "操作流程", "流程优化", "标准化管理"]
    },
    {
        "cat1": "07-效率方法", "cat2": "效率工具",
        "keywords": ["工具", "软件", "app", "自动化", "脚本", "效率神器", 
                    "生产力工具", "效率工具", "n8n", "zapier", "ifttt", "automation"],
        "content_patterns": ["效率工具", "自动化工具", "生产力软件", "工具推荐", "脚本自动化"]
    },
    
    # ===== 08-技术开发 =====
    {
        "cat1": "08-技术开发", "cat2": "基础设施",
        "keywords": ["nas", "服务器", "外网访问", "内网穿透", "安全防护", "网络配置", 
                    "cloudflare", "隧道", "frp", "ngrok", "ddns", "域名", "ssl", "vpn", "代理"],
        "content_patterns": ["NAS配置", "服务器搭建", "内网穿透", "网络安全", "外网访问"]
    },
    {
        "cat1": "08-技术开发", "cat2": "系统设计",
        "keywords": ["系统", "架构", "设计", "系统设计", "架构设计", "系统架构", 
                    "微服务", "分布式", "高并发", "高可用"],
        "content_patterns": ["系统架构", "架构设计", "微服务架构", "分布式系统", "高并发设计"]
    },
    {
        "cat1": "08-技术开发", "cat2": "开源项目",
        "keywords": ["开源", "github", "开源项目", "opensource", "社区", "贡献", "github项目"],
        "content_patterns": ["开源项目", "GitHub项目", "开源工具", "开源社区", "开源贡献"]
    },
    
    # ===== 09-内容创作 =====
    {
        "cat1": "09-内容创作", "cat2": "自媒体",
        "keywords": ["公众号", "自媒体", "知乎", "小红书", "b站", "内容平台", 
                    "运营", "涨粉", "流量", "自媒体运营"],
        "content_patterns": ["自媒体运营", "公众号运营", "涨粉技巧", "内容平台", "流量获取"]
    },
    {
        "cat1": "09-内容创作", "cat2": "短视频",
        "keywords": ["短视频", "抖音", "视频号", "快手", "剪辑", "视频制作", 
                    "短视频运营", "vlog", "视频创作"],
        "content_patterns": ["短视频制作", "抖音运营", "视频剪辑", "短视频技巧", "视频创作"]
    },
    {
        "cat1": "09-内容创作", "cat2": "文案写作",
        "keywords": ["写作", "文案", "标题", "写作技巧", "写作方法", "copywriting", 
                    "爆款文案", "文案技巧", "写作指南"],
        "content_patterns": ["文案写作", "写作技巧", "标题写作", "爆款文案", "写作方法"]
    },
    
    # ===== 10-企业管理 =====
    {
        "cat1": "10-企业管理", "cat2": "企业战略",
        "keywords": ["战略", "商业模式", "竞争", "护城河", "企业战略", "战略规划", 
                    "战略管理", "战略思维", "公司战略", "业务战略"],
        "content_patterns": ["企业战略", "商业模式", "战略规划", "竞争策略", "战略管理"]
    },
    {
        "cat1": "10-企业管理", "cat2": "组织建设",
        "keywords": ["组织", "架构", "组织架构", "组织设计", "组织文化", 
                    "组织变革", "组织结构", "组织优化"],
        "content_patterns": ["组织建设", "组织架构", "组织设计", "组织文化", "组织变革"]
    },
    
    # ===== 11-投资理财 =====
    {
        "cat1": "11-投资理财", "cat2": "股票投资",
        "keywords": ["股票", "a股", "港股", "美股", "投资", "炒股", "价值投资", 
                    "技术分析", "k线", "选股", "股市", "大盘"],
        "content_patterns": ["股票投资", "价值投资", "技术分析", "选股技巧", "股市分析"]
    },
    {
        "cat1": "11-投资理财", "cat2": "赚钱思维",
        "keywords": ["赚钱", "副业", "变现", "搞钱", "收入", "财富自由", 
                    "被动收入", "睡后收入", "如何赚钱", "赚钱方法", "赚钱项目"],
        "content_patterns": ["赚钱方法", "副业变现", "财富自由", "被动收入", "如何搞钱"]
    },
    
    # ===== 12-行业洞察 =====
    {
        "cat1": "12-行业洞察", "cat2": "供应链",
        "keywords": ["供应链", "srm", "采购", "供应商", "库存", "物流", 
                    "scm", "supply chain", "供应商管理", "供应链优化"],
        "content_patterns": ["供应链管理", "采购管理", "库存优化", "物流管理", "供应商"]
    },
    {
        "cat1": "12-行业洞察", "cat2": "行业研究",
        "keywords": ["行业", "研究", "行业分析", "行业报告", "行业洞察", 
                    "industry research", "行业趋势", "行业研究"],
        "content_patterns": ["行业研究", "行业分析", "行业报告", "行业洞察", "行业趋势"]
    },
    
    # ===== 13-个人成长 =====
    {
        "cat1": "13-个人成长", "cat2": "习惯养成",
        "keywords": ["习惯", "自律", "养成", "打卡", "habit", "atomic habits", 
                    "习惯养成", "好习惯", "习惯培养"],
        "content_patterns": ["习惯养成", "自律方法", "习惯培养", "好习惯", "习惯打卡"]
    },
    {
        "cat1": "13-个人成长", "cat2": "个人成长",
        "keywords": ["成长", "提升", "自我提升", "个人成长", "自我成长", 
                    "终身学习", "认知升级", "突破", "破局", "蜕变", "逆袭"],
        "content_patterns": ["个人成长", "自我提升", "认知升级", "终身学习", "成长方法"]
    },
    
    # ===== 14-经典阅读 =====
    {
        "cat1": "14-经典阅读", "cat2": "书籍精华",
        "keywords": ["读书笔记", "读后感", "书评", "精华", "书摘", "核心观点", 
                    "书籍总结", "好书推荐", "《", "》", "读书分享", "读书心得"],
        "content_patterns": ["读书笔记", "书评", "书籍推荐", "读书心得", "书摘"]
    },
]

def log(message, level="INFO"):
    """记录日志"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    emoji = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️", "FIXED": "🔧"}
    log_msg = f"[{timestamp}] {emoji.get(level, 'ℹ️')} {message}"
    print(log_msg)
    
    os.makedirs(LOG_FILE.parent, exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(log_msg + '\n')

def read_article_content(filepath):
    """读取文章完整内容"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取frontmatter
        title = ""
        desc = ""
        body = ""
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                fm_text = parts[1]
                for line in fm_text.strip().split('\n'):
                    if line.startswith('title:'):
                        title = line.split(':', 1)[1].strip()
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
        
        # 清理正文
        body_clean = re.sub(r'#.*?\n', ' ', body)
        body_clean = re.sub(r'\[.*?\]\(.*?\)', ' ', body_clean)
        body_clean = re.sub(r'\*\*|__|\*\*|__', ' ', body_clean)
        body_clean = re.sub(r'- |\d+\. ', ' ', body_clean)
        body_clean = body_clean.strip()[:1500]  # 取前1500字
        
        return {
            "title": title,
            "desc": desc,
            "body": body_clean,
            "filepath": filepath
        }
    except Exception as e:
        log(f"读取失败: {filepath.name} - {e}", "ERROR")
        return None

def classify_by_content(article):
    """
    基于内容深度分类
    """
    full_text = f"{article['title']} {article['desc']} {article['body']}".lower()
    
    best_match = None
    best_score = 0
    best_rule = None
    
    for rule in CONTENT_RULES:
        score = 0
        matched_keywords = []
        
        # 关键词匹配
        for kw in rule.get("keywords", []):
            if kw.lower() in full_text:
                score += 2
                matched_keywords.append(kw)
        
        # 内容模式匹配
        for pattern in rule.get("content_patterns", []):
            if pattern.lower() in full_text:
                score += 3
                matched_keywords.append(f"【{pattern}】")
        
        if score > best_score:
            best_score = score
            best_match = (rule["cat1"], rule["cat2"])
            best_rule = matched_keywords
    
    if best_match and best_score >= 3:  # 至少3分才算有效匹配
        confidence = min(0.95, 0.4 + best_score * 0.05)
        return (*best_match, confidence, best_rule)
    
    return None, None, 0, []

def move_article(article, cat1, cat2, confidence):
    """移动文章到正确分类"""
    target_dir = BASE_DIR / cat1 / cat2
    target_dir.mkdir(parents=True, exist_ok=True)
    
    source_file = article["filepath"]
    filename = source_file.name
    target_path = target_dir / filename
    
    # 处理重名
    counter = 1
    while target_path.exists():
        stem = source_file.stem
        target_path = target_dir / f"{stem}_{counter}.md"
        counter += 1
    
    try:
        # 更新内容中的分类信息
        with open(source_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新frontmatter
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                fm_lines = parts[1].strip().split('\n')
                new_fm_lines = []
                cat1_pure = cat1.split('-', 1)[1] if '-' in cat1 else cat1
                
                for line in fm_lines:
                    if line.startswith('category_1:'):
                        new_fm_lines.append(f'category_1: {cat1_pure}')
                    elif line.startswith('category_2:'):
                        new_fm_lines.append(f'category_2: {cat2}')
                    elif line.startswith('confidence:'):
                        new_fm_lines.append(f'confidence: {int(confidence*100)}%')
                    elif line.startswith('reviewed:'):
                        new_fm_lines.append('reviewed: true')
                    elif line.startswith('review_date:'):
                        new_fm_lines.append(f'review_date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
                    else:
                        new_fm_lines.append(line)
                
                # 添加缺少的字段
                if not any('category_1:' in line for line in fm_lines):
                    new_fm_lines.append(f'category_1: {cat1_pure}')
                if not any('category_2:' in line for line in fm_lines):
                    new_fm_lines.append(f'category_2: {cat2}')
                if not any('confidence:' in line for line in fm_lines):
                    new_fm_lines.append(f'confidence: {int(confidence*100)}%')
                if not any('reviewed:' in line for line in fm_lines):
                    new_fm_lines.append('reviewed: true')
                if not any('review_date:' in line for line in fm_lines):
                    new_fm_lines.append(f'review_date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
                
                new_content = '---\n' + '\n'.join(new_fm_lines) + '\n---' + parts[2]
                
                with open(target_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                
                # 删除原文件
                source_file.unlink()
                return True, f"已移动到 {cat1}/{cat2}"
        
        # 如果无法解析，直接移动
        shutil.move(str(source_file), str(target_path))
        return True, f"已移动到 {cat1}/{cat2} (直接移动)"
        
    except Exception as e:
        return False, f"移动失败: {e}"

def main():
    """主函数"""
    log("=" * 70)
    log("Cubox 待复核文章 - 基于内容的深度分类器启动")
    log("=" * 70)
    
    # 获取所有待复核文章
    review_files = list(REVIEW_DIR.glob("*.md"))
    total = len(review_files)
    
    log(f"发现 {total} 篇待复核文章")
    
    if total == 0:
        log("没有待复核文章", "SUCCESS")
        return
    
    success_count = 0
    failed_count = 0
    stats = {}
    
    for i, filepath in enumerate(review_files, 1):
        try:
            # 读取文章内容
            article = read_article_content(filepath)
            if not article:
                failed_count += 1
                continue
            
            # 基于内容分类
            cat1, cat2, confidence, matched = classify_by_content(article)
            
            if cat1 is None:
                log(f"[{i}/{total}] ⚠️ 无法分类: {article['title'][:50]}...")
                failed_count += 1
                continue
            
            # 移动文章
            success, msg = move_article(article, cat1, cat2, confidence)
            
            if success:
                success_count += 1
                
                # 统计
                key = f"{cat1}/{cat2}"
                stats[key] = stats.get(key, 0) + 1
                
                if success_count % 50 == 0:
                    log(f"  已处理 {success_count}/{total} 篇...")
            else:
                log(f"[{i}/{total}] ❌ {article['title'][:50]}... - {msg}")
                failed_count += 1
                
        except Exception as e:
            log(f"[{i}/{total}] ❌ 错误: {filepath.name} - {e}", "ERROR")
            failed_count += 1
    
    # 输出统计
    log("\n" + "=" * 70)
    log("📊 基于内容的深度分类完成")
    log("=" * 70)
    log(f"总处理: {total} 篇")
    log(f"成功归类: {success_count} 篇")
    log(f"无法分类: {failed_count} 篇")
    
    if stats:
        log("\n分类分布 (前20):")
        sorted_stats = sorted(stats.items(), key=lambda x: -x[1])
        for cat, count in sorted_stats[:20]:
            log(f"  - {cat}: {count} 篇")
    
    log("=" * 70)

if __name__ == "__main__":
    main()
