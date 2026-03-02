#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox V4.0 精准重新分类器
==========================
功能：基于文章标题深度分析，纠正错误分类，确保一级和二级主题精准匹配

问题识别:
1. 原分类只基于简单关键词，未考虑标题整体语义
2. 很多文章被错误归类（如技术文章归到笔记方法）
3. 需要重新设计分类规则
"""

import os
import re
import json
import shutil
from pathlib import Path
from datetime import datetime

# 配置
BASE_DIR = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox-V4"
LOG_FILE = Path.home() / ".openclaw/workspace/logs" / f"cubox_precise_reclassify_{datetime.now().strftime('%Y%m%d')}.log"

# 精确的分类规则（基于标题整体语义）
CLASSIFICATION_RULES = [
    # ===== 01-AI技术 =====
    {
        "cat1": "01-AI技术", "cat2": "大模型应用",
        "patterns": [
            r"gpt|claude|kimi|llm|大模型|chatgpt|生成式ai|aigc|通义千问|文心一言|百模大战|模型训练",
            r"chatgpt|bard|gemini|文心一言|通义千问|讯飞星火|智谱"
        ],
        "exclude": ["笔记", "读书", "赚钱"]  # 排除这些词
    },
    {
        "cat1": "01-AI技术", "cat2": "OpenClaw-Agent",
        "patterns": [
            r"openclaw|claw|agent|智能体|mcp|skill|gateway|飞书bot|clawdchat|openclaw",
            r"dify|fastgpt|bot|机器人|自动化流程|workflow"
        ]
    },
    {
        "cat1": "01-AI技术", "cat2": "AI编程",
        "patterns": [
            r"cursor|trae|vibe.coding|ai编程|代码生成|copilot|github.copilot|ai写代码",
            r"cursor|windsurf|cline|编程|代码|开发工具"
        ]
    },
    
    # ===== 02-知识管理 =====
    {
        "cat1": "02-知识管理", "cat2": "笔记方法",
        "patterns": [
            r"obsidian|notion|cubox|笔记|双链|zettelkasten|卡片盒|笔记法|知识管理工具",
            r"第二大脑|个人知识库|笔记系统|笔记方法"
        ],
        "exclude": ["nas|服务器|编程|代码|开发|安装|配置"]  # 排除技术类
    },
    {
        "cat1": "02-知识管理", "cat2": "阅读技巧",
        "patterns": [
            r"阅读|速读|精读|读书|书单|阅读方法|拆书|阅读笔记|如何阅读|阅读技巧"
        ],
        "exclude": ["赚钱|投资|股票|职场|管理"]  # 排除非阅读类
    },
    
    # ===== 03-职场成长 =====
    {
        "cat1": "03-职场成长", "cat2": "领导力",
        "patterns": [
            r"领导|管理.*团队|下属|中层|领导力|带团队|管理能力|leadership|管理艺术",
            r"向上管理|向下管理|团队管理|人员管理"
        ]
    },
    {
        "cat1": "03-职场成长", "cat2": "沟通表达",
        "patterns": [
            r"沟通|表达|汇报|演讲|话术|说服|谈判|表达能力|presentation|说话技巧",
            r"高情商|人际沟通|职场沟通"
        ]
    },
    {
        "cat1": "03-职场成长", "cat2": "升职加薪",
        "patterns": [
            r"升职|加薪|晋升|跳槽|涨薪|职业发展|career|升职加薪|职场进阶",
            r"工资|薪水|待遇|福利|职级"
        ]
    },
    {
        "cat1": "03-职场成长", "cat2": "职场认知",
        "patterns": [
            r"职场|工作|同事|老板|办公室|职场政治|职场新人|职场规则|职场经验",
            r"打工人|996|加班|工作方法"
        ]
    },
    
    # ===== 04-毛选智慧 =====
    {
        "cat1": "04-毛选智慧", "cat2": "矛盾论",
        "patterns": [
            r"毛选|毛泽东|矛盾论|辩证法|对立统一|矛盾|辩证思维|实践论",
            r"论持久战|战略问题|调查研究"
        ]
    },
    
    # ===== 05-兵法谋略 =====
    {
        "cat1": "05-兵法谋略", "cat2": "孙子兵法",
        "patterns": [
            r"孙子兵法|谋略|计策|兵法|三十六计|战争|军事|谋略"
        ]
    },
    {
        "cat1": "05-兵法谋略", "cat2": "做局布局",
        "patterns": [
            r"做局|布局|设局|破局|格局|局|操盘手|布局思维"
        ]
    },
    
    # ===== 06-认知思维 =====
    {
        "cat1": "06-认知思维", "cat2": "批判性思维",
        "patterns": [
            r"思维|认知|思考|逻辑|第一性原理|批判性思维|critical.thinking",
            r"独立思考|深度思考|思维模式"
        ]
    },
    {
        "cat1": "06-认知思维", "cat2": "心理学",
        "patterns": [
            r"心理学|心理|情绪|动机|潜意识|行为心理学|认知心理学|社会心理学"
        ]
    },
    {
        "cat1": "06-认知思维", "cat2": "决策模型",
        "patterns": [
            r"决策|选择|判断|模型|框架|决策树|决策模型|如何决策",
            r"决策方法|决策技巧"
        ]
    },
    
    # ===== 07-效率方法 =====
    {
        "cat1": "07-效率方法", "cat2": "SOP",
        "patterns": [
            r"sop|流程|标准|规范|标准化|操作流程|作业指导书|流程优化|流程设计",
            r"标准化|流程管理|工作流"
        ]
    },
    {
        "cat1": "07-效率方法", "cat2": "效率工具",
        "patterns": [
            r"工具|软件|app|自动化|脚本|效率神器|生产力工具|效率工具",
            r"n8n|zapier|ifttt|automation"
        ],
        "exclude": ["nas|服务器|开发|编程"]  # 排除纯技术
    },
    {
        "cat1": "07-效率方法", "cat2": "时间管理",
        "patterns": [
            r"时间|番茄|gtd|日程|计划|时间管理|效率|productive|时间规划",
            r"时间分配|精力管理|专注"
        ]
    },
    
    # ===== 08-技术开发 =====
    {
        "cat1": "08-技术开发", "cat2": "系统设计",
        "patterns": [
            r"系统.*设计|架构.*设计|系统设计|架构设计|系统架构|微服务|分布式|高并发"
        ]
    },
    {
        "cat1": "08-技术开发", "cat2": "DevOps",
        "patterns": [
            r"devops|ci/cd|jenkins|docker|kubernetes|k8s|自动化部署|容器|云原生"
        ]
    },
    {
        "cat1": "08-技术开发", "cat2": "编程语言",
        "patterns": [
            r"python|java|javascript|go|rust|编程语言|语言对比|编程入门|代码"
        ]
    },
    {
        "cat1": "08-技术开发", "cat2": "开源项目",
        "patterns": [
            r"开源|github|开源项目|opensource|社区|贡献|github项目"
        ]
    },
    # 新增：技术基础设施
    {
        "cat1": "08-技术开发", "cat2": "基础设施",
        "patterns": [
            r"nas|服务器|外网访问|内网穿透|安全防护|网络配置|cloudflare|隧道",
            r"frp|ngrok|ddns|域名|ssl|vpn|代理"
        ]
    },
    
    # ===== 09-内容创作 =====
    {
        "cat1": "09-内容创作", "cat2": "自媒体",
        "patterns": [
            r"公众号|自媒体|知乎|小红书|b站|内容平台|运营|涨粉|流量"
        ]
    },
    {
        "cat1": "09-内容创作", "cat2": "短视频",
        "patterns": [
            r"短视频|抖音|视频号|快手|剪辑|视频制作|短视频运营|vlog"
        ]
    },
    {
        "cat1": "09-内容创作", "cat2": "文案写作",
        "patterns": [
            r"写作|文案|标题|写作技巧|写作方法|copywriting|爆款文案"
        ]
    },
    
    # ===== 10-企业管理 =====
    {
        "cat1": "10-企业管理", "cat2": "企业战略",
        "patterns": [
            r"战略|商业模式|竞争|护城河|企业战略|战略规划|战略管理|战略思维",
            r"公司战略|业务战略"
        ]
    },
    {
        "cat1": "10-企业管理", "cat2": "组织建设",
        "patterns": [
            r"组织|架构|组织架构|组织设计|组织文化|组织变革|组织结构"
        ]
    },
    {
        "cat1": "10-企业管理", "cat2": "人才管理",
        "patterns": [
            r"人才|招聘|hr|人力资源|绩效|人才管理|人才培养|员工管理"
        ]
    },
    
    # ===== 11-投资理财 =====
    {
        "cat1": "11-投资理财", "cat2": "股票投资",
        "patterns": [
            r"股票|a股|港股|美股|投资|炒股|价值投资|技术分析|k线|选股"
        ]
    },
    {
        "cat1": "11-投资理财", "cat2": "资产配置",
        "patterns": [
            r"资产配置|资产|配置|多元化|投资组合|allocation|理财规划"
        ]
    },
    {
        "cat1": "11-投资理财", "cat2": "赚钱思维",
        "patterns": [
            r"赚钱|副业|变现|搞钱|收入|财富自由|被动收入|睡后收入",
            r"如何赚钱|赚钱方法|赚钱项目"
        ]
    },
    
    # ===== 12-行业洞察 =====
    {
        "cat1": "12-行业洞察", "cat2": "供应链",
        "patterns": [
            r"供应链|srm|采购|供应商|库存|物流|scm|supply.chain|供应商管理"
        ]
    },
    {
        "cat1": "12-行业洞察", "cat2": "SaaS",
        "patterns": [
            r"saas|b2b|企业服务|软件服务|订阅|云服务|paas|saas产品"
        ]
    },
    {
        "cat1": "12-行业洞察", "cat2": "行业研究",
        "patterns": [
            r"行业|研究|行业分析|行业报告|行业洞察|industry.research|行业趋势"
        ]
    },
    
    # ===== 13-个人成长 =====
    {
        "cat1": "13-个人成长", "cat2": "习惯养成",
        "patterns": [
            r"习惯|自律|养成|打卡|habit|atomic.habits|习惯养成|好习惯"
        ]
    },
    {
        "cat1": "13-个人成长", "cat2": "目标管理",
        "patterns": [
            r"目标|okr|计划|愿景|goal|目标管理|目标设定|年度计划|人生规划"
        ]
    },
    {
        "cat1": "13-个人成长", "cat2": "个人成长",
        "patterns": [
            r"成长|提升|自我提升|个人成长|自我成长|终身学习|认知升级",
            r"突破|破局|蜕变|逆袭"
        ]
    },
    
    # ===== 14-经典阅读 =====
    {
        "cat1": "14-经典阅读", "cat2": "书籍精华",
        "patterns": [
            r"读书笔记|读后感|书评|精华|书摘|核心观点|书籍总结|好书推荐",
            r"《.*》|读书分享|读书心得"
        ],
        "exclude": ["nas|服务器|编程|代码|开发"]  # 排除技术类书评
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

def extract_title(filepath):
    """从文件路径提取标题"""
    # 从文件名提取（去掉.md）
    filename = filepath.stem
    
    # 尝试从frontmatter读取
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                for line in parts[1].strip().split('\n'):
                    if line.startswith('title:'):
                        return line.split(':', 1)[1].strip()
    except:
        pass
    
    return filename

def classify_article(title):
    """
    基于标题进行精确分类
    """
    title_lower = title.lower()
    
    for rule in CLASSIFICATION_RULES:
        cat1 = rule["cat1"]
        cat2 = rule["cat2"]
        patterns = rule.get("patterns", [])
        exclude = rule.get("exclude", [])
        
        # 检查排除词
        excluded = False
        for exc in exclude:
            if re.search(exc, title_lower):
                excluded = True
                break
        
        if excluded:
            continue
        
        # 检查匹配模式
        for pattern in patterns:
            if re.search(pattern, title_lower):
                return cat1, cat2, pattern
    
    return None, None, None

def move_file(filepath, target_dir):
    """移动文件到目标目录"""
    target_dir.mkdir(parents=True, exist_ok=True)
    
    filename = filepath.name
    target_path = target_dir / filename
    
    # 处理重名
    counter = 1
    while target_path.exists() and target_path != filepath:
        stem = filepath.stem
        target_path = target_dir / f"{stem}_{counter}.md"
        counter += 1
    
    if target_path == filepath:
        return False, "已在正确位置"
    
    try:
        shutil.move(str(filepath), str(target_path))
        return True, f"已移动到 {target_dir.name}"
    except Exception as e:
        return False, f"移动失败: {e}"

def main():
    """主函数"""
    log("=" * 70)
    log("Cubox V4.0 精准重新分类器启动")
    log("=" * 70)
    
    total_checked = 0
    total_moved = 0
    total_errors = 0
    error_cases = []
    
    # 遍历所有二级目录下的文件
    for cat1_dir in sorted(BASE_DIR.glob("[0-9]*-*")):
        if not cat1_dir.is_dir() or cat1_dir.name == "00-待复核":
            continue
        
        cat1_name = cat1_dir.name
        
        # 遍历二级目录
        for subcat_dir in cat1_dir.glob("*/"):
            if not subcat_dir.is_dir():
                continue
            
            subcat_name = subcat_dir.name
            md_files = list(subcat_dir.glob("*.md"))
            
            if not md_files:
                continue
            
            log(f"\n📂 检查: {cat1_name}/{subcat_name} ({len(md_files)}篇)")
            
            for md_file in md_files:
                total_checked += 1
                
                # 提取标题
                title = extract_title(md_file)
                
                # 重新分类
                new_cat1, new_cat2, matched_pattern = classify_article(title)
                
                if new_cat1 is None:
                    # 无法分类，移到待复核
                    review_dir = BASE_DIR / "00-待复核"
                    success, msg = move_file(md_file, review_dir)
                    if success:
                        log(f"  ⚠️ 无法分类，移到待复核: {title[:50]}...")
                        total_errors += 1
                        error_cases.append({
                            "title": title,
                            "from": f"{cat1_name}/{subcat_name}",
                            "to": "待复核",
                            "reason": "无法匹配任何分类规则"
                        })
                    continue
                
                # 检查是否需要移动
                current_cat1 = cat1_name
                current_cat2 = subcat_name
                
                if new_cat1 != current_cat1 or new_cat2 != current_cat2:
                    # 需要重新分类
                    target_dir = BASE_DIR / new_cat1 / new_cat2
                    success, msg = move_file(md_file, target_dir)
                    
                    if success:
                        log(f"  🔧 纠正: {title[:50]}...")
                        log(f"     从: {current_cat1}/{current_cat2}")
                        log(f"     到: {new_cat1}/{new_cat2}")
                        log(f"     匹配: {matched_pattern}")
                        total_moved += 1
                        error_cases.append({
                            "title": title,
                            "from": f"{current_cat1}/{current_cat2}",
                            "to": f"{new_cat1}/{new_cat2}",
                            "reason": f"匹配: {matched_pattern}"
                        })
    
    # 输出统计
    log("\n" + "=" * 70)
    log("📊 精准重新分类完成")
    log("=" * 70)
    log(f"总检查: {total_checked} 篇")
    log(f"重新分类: {total_moved} 篇")
    log(f"无法分类: {total_errors} 篇")
    
    if error_cases:
        log(f"\n重新分类详情 (前20):")
        for i, case in enumerate(error_cases[:20], 1):
            log(f"  {i}. {case['title'][:40]}...")
            log(f"     {case['from']} → {case['to']}")
    
    log("=" * 70)

if __name__ == "__main__":
    main()
