#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cubox V4.0 文章智能分类器
基于标题和描述的AI语义分析分类
"""

import csv
import re
import os
import json
from datetime import datetime
from pathlib import Path

# 分类体系定义
CATEGORY_SYSTEM = {
    "AI技术": {
        "keywords": ["AI", "人工智能", "大模型", "GPT", "ChatGPT", "Claude", "OpenAI", "LLM", "机器学习", "深度学习", 
                    "Prompt", "提示词", "AIGC", "生成式AI", "Agent", "智能体", "Copilot", "编程", "代码", "开发",
                    "扣子", "Coze", "Dify", "LangChain", "RAG", "向量", "embedding", "API", "AI编程", "Vibe Coding",
                    "模型训练", " fine-tuning", "Gemini", "Kimi", "文心", "通义", "千问", "OpenClaw", "AI工具"],
        "subcategories": {
            "大模型应用": ["大模型", "GPT", "ChatGPT", "Claude", "Gemini", "Kimi", "应用", "实战"],
            "OpenClaw-Agent": ["OpenClaw", "Claw", "Agent", "智能体", "Skill", "技能"],
            "Prompt工程": ["Prompt", "提示词", "提示工程", "提示设计"],
            "AI编程": ["编程", "代码", "开发", "Vibe Coding", "GitHub", "Copilot", "Cursor", "Claude Code"],
            "AI产品": ["产品", "AI产品", "AI工具", "应用", "SaaS", "平台"],
            "AI商业": ["AI创业", "AI变现", "商业化", "商业模式"]
        }
    },
    "知识管理": {
        "keywords": ["知识管理", "笔记", "Obsidian", "Notion", "Roam", "Logseq", "印象笔记", "Evernote",
                    "知识库", "知识图谱", "第二大脑", "PKM", "Zettelkasten", "卡片笔记", "双链",
                    "学习", "阅读", "读书笔记", "知识沉淀", "信息整理", "资料收集", "收藏", "Cubox",
                    "NotebookLM", "IMA", "ima", "腾讯文档", "Get笔记", "flomo", "浮墨"],
        "subcategories": {
            "笔记方法": ["笔记", "方法", "体系", "Zettelkasten", "卡片笔记"],
            "阅读技巧": ["阅读", "读书", "速读", "精读", "阅读方法"],
            "知识库搭建": ["知识库", "Obsidian", "Notion", "搭建", "系统", "第二大脑"],
            "学习科学": ["学习", "记忆", "认知", "学习方法", "费曼"],
            "信息筛选": ["信息", "筛选", "过滤", "RSS", "信息源"]
        }
    },
    "职场成长": {
        "keywords": ["职场", "工作", "职业发展", "晋升", "升职", "加薪", "领导", "管理", "团队",
                    "同事", "沟通", "汇报", "述职", "绩效", "KPI", "OKR", "年终总结", "职业规划",
                    "跳槽", "面试", "简历", "HR", "人际关系", "办公室", "企业文化", "员工",
                    "中层", "高管", "执行力", "效率", "加班", "996", "工作方法"],
        "subcategories": {
            "领导力": ["领导", "管理", "团队", "领导力", "带团队", " manager"],
            "沟通表达": ["沟通", "表达", "说话", "演讲", "汇报", "谈判", "说服"],
            "述职汇报": ["述职", "汇报", "PPT", "年终总结", "汇报技巧"],
            "升职加薪": ["晋升", "升职", "加薪", "涨薪", "职业发展"],
            "职场认知": ["职场", "认知", "思维", "格局", "视野", "潜规则"]
        }
    },
    "毛选智慧": {
        "keywords": ["毛选", "毛泽东", "毛泽东选集", "矛盾论", "实践论", "持久战", "论持久战",
                    "为人民服务", "群众路线", "实事求是", "调查研究", "战略", "战术",
                    "唯物辩证法", "辩证法", "阶级分析", "农村包围城市", "星星之火",
                    "毛选智慧", "毛选思维", "读毛选", "学习毛选", "教员"],
        "subcategories": {
            "矛盾论": ["矛盾", "矛盾论", "对立统一", "主要矛盾"],
            "实践论": ["实践", "实践论", "认识", "知行合一"],
            "战略思维": ["战略", "持久战", "全局", "持久战"],
            "调查研究": ["调查", "研究", "实事求是", "调研"],
            "群众路线": ["群众", "群众路线", "为人民服务"]
        }
    },
    "兵法谋略": {
        "keywords": ["孙子兵法", "三十六计", "兵法", "谋略", "策略", "计谋", "权谋", "做局", "布局",
                    "博弈", "博弈论", "竞争", "战略", "战术", "鬼谷子", "纵横", "战国策",
                    "资治通鉴", "史记", "历史", "古代智慧", "国学", "传统文化", "兵书"],
        "subcategories": {
            "孙子兵法": ["孙子", "兵法", "三十六计", "知己知彼", "上兵伐谋"],
            "做局布局": ["做局", "布局", "谋略", "计谋", "权谋"],
            "博弈论": ["博弈", "博弈论", "囚徒困境", "纳什均衡", "策略"],
            "竞争策略": ["竞争", "策略", "战术", "战略"]
        }
    },
    "认知思维": {
        "keywords": ["认知", "思维", "思考", "逻辑", "批判性思维", "系统思维", "结构化思维",
                    "第一性原理", "思维模型", "心智", "心智模式", "心理学", "行为经济学",
                    "决策", "判断", "偏见", "启发式", "快思慢想", "思考快与慢", "卡尼曼",
                    "查理芒格", "多元思维模型", "金字塔原理", "MECE", "黄金圈", "黄金思维圈"],
        "subcategories": {
            "批判性思维": ["批判", "批判性", "逻辑", "论证", "谬误", "理性"],
            "逻辑推理": ["逻辑", "推理", "演绎", "归纳", "论证"],
            "心理学": ["心理", "心理学", "行为", "情绪", "认知偏差"],
            "决策模型": ["决策", "判断", "选择", "模型", "框架"],
            "心智模式": ["心智", "模式", "思维定式", "范式"]
        }
    },
    "效率方法": {
        "keywords": ["效率", " productivity", "时间管理", "番茄工作法", "GTD", "Getting Things Done",
                    "精力管理", "习惯", "自律", "拖延", "专注力", "深度工作", "SOP", "流程",
                    "ITIL", "DevOps", "Agile", "敏捷", "Scrum", "看板", "项目管理", "PMP",
                    "工具", "软件", "自动化", "工作流", "workflow", "Notion模板", "模板"],
        "subcategories": {
            "SOP": ["SOP", "流程", "标准", "规范", "标准化"],
            "ITIL": ["ITIL", "IT服务", "运维", "流程管理"],
            "效率工具": ["工具", "软件", "神器", "推荐", "App", "插件"],
            "项目管理": ["项目", "管理", "PM", "PMP", "敏捷", "Scrum"],
            "时间管理": ["时间", "番茄", "GTD", "日程", "计划"]
        }
    },
    "技术开发": {
        "keywords": ["开发", "编程", "代码", "程序员", "工程师", "架构", "系统设计", "数据库",
                    "前端", "后端", "全栈", "Python", "Java", "JavaScript", "TypeScript", "Go",
                    "Rust", "C++", "算法", "数据结构", "开源", "GitHub", "Git", "Linux",
                    "Docker", "Kubernetes", "K8s", "云原生", "微服务", "DevOps", "CI/CD",
                    "API", "接口", "性能优化", "高并发", "分布式", "大数据"],
        "subcategories": {
            "系统设计": ["系统", "设计", "架构", "方案", "建模"],
            "架构设计": ["架构", "微服务", "分布式", "高可用"],
            "开源项目": ["开源", "GitHub", "项目", "工具"],
            "编程语言": ["Python", "Java", "JavaScript", "Go", "编程", "语言"],
            "DevOps": ["DevOps", "Docker", "K8s", "CI/CD", "运维", "部署"]
        }
    },
    "内容创作": {
        "keywords": ["自媒体", "公众号", "小红书", "抖音", "B站", "知乎", "写作", "文案", "内容",
                    "创作", "创作者", "IP", "个人IP", "网红", "博主", "UP主", "视频", "短视频",
                    "直播", "带货", "变现", "流量", "粉丝", "运营", "新媒体", "矩阵", "爆款"],
        "subcategories": {
            "自媒体": ["自媒体", "公众号", "博主", "创作者", "IP"],
            "短视频": ["抖音", "视频", "短视频", "B站", "剪辑"],
            "文案写作": ["写作", "文案", "标题", "内容", "编辑"],
            "个人IP": ["个人IP", "IP打造", "品牌", "人设", "影响力"],
            "内容策略": ["内容", "策略", "选题", "爆款", "运营"]
        }
    },
    "企业管理": {
        "keywords": ["企业", "公司", "管理", "组织", "战略", "文化", "人才", "人力资源", "HR",
                    "招聘", "培训", "绩效", "考核", "薪酬", "制度", "流程", "变革", "创新",
                    "商业模式", "商业", "创业", "创始人", "CEO", "高管", "团队建设", "组织架构",
                    "阿米巴", "OKR", "KPI", "精益", "六西格玛", "TOC", "瓶颈理论"],
        "subcategories": {
            "企业战略": ["战略", "规划", "愿景", "使命", "目标"],
            "组织建设": ["组织", "架构", "结构", "变革", "重组"],
            "人才管理": ["人才", "招聘", "培养", "梯队", "HR"],
            "企业文化": ["文化", "价值观", "使命", "愿景"],
            "商业模式": ["商业模式", "盈利模式", "变现", "营收"]
        }
    },
    "投资理财": {
        "keywords": ["投资", "理财", "股票", "基金", "债券", "期货", "外汇", "黄金", "加密货币",
                    "比特币", "以太坊", "区块链", "资产配置", "财富管理", "财务自由", "FIRE",
                    "财报", "财务分析", "财报分析", "估值", "PE", "PB", "ROE", "基本面",
                    "技术分析", "K线", "趋势", "量化", "对冲", "风险", "保险", "养老", "储蓄",
                    "纳瓦尔", "穷爸爸富爸爸", "巴菲特", "段永平", "价值投资"],
        "subcategories": {
            "股票投资": ["股票", "股市", "A股", "港股", "美股", "炒股"],
            "资产配置": ["资产", "配置", "组合", "分散", "多元化"],
            "风险管理": ["风险", "对冲", "保险", "安全", "止损"],
            "财报分析": ["财报", "财务", "报表", "分析", "估值"],
            "宏观趋势": ["宏观", "经济", "趋势", "周期", "政策"]
        }
    },
    "行业洞察": {
        "keywords": ["行业", "产业", "市场", "趋势", "分析", "研究", "报告", "洞察", "观察",
                    "供应链", "产业链", "SaaS", "B2B", "电商", "零售", "消费", "品牌",
                    "互联网", "科技", "AI", "人工智能", "新能源", "半导体", "芯片",
                    "医疗", "教育", "金融", "房地产", "汽车", "制造业", "咨询", "麦肯锡", "BCG", "贝恩"],
        "subcategories": {
            "供应链": ["供应链", "采购", "物流", "库存", "供应商"],
            "SaaS": ["SaaS", "B2B", "企业服务", "软件"],
            "市场趋势": ["市场", "趋势", "未来", "预测", "展望"],
            "行业研究": ["行业", "研究", "报告", "分析", "洞察"],
            "竞争分析": ["竞争", "竞品", "对手", "分析", "调研"]
        }
    },
    "个人成长": {
        "keywords": ["成长", "自我提升", "自我完善", "精进", "修炼", "觉醒", "认知升级",
                    "习惯", "早起", "阅读", "运动", "冥想", "写作", "学习", "终身学习",
                    "目标", "计划", "愿景", "人生规划", "年度规划", "复盘", "反思",
                    "情绪", "情商", "逆商", "抗压", "心态", "正能量", "励志", "鸡汤",
                    "35岁", "中年危机", "转型", "副业", "斜杠", "自由职业"],
        "subcategories": {
            "习惯养成": ["习惯", "养成", "21天", "微习惯", "自律"],
            "目标管理": ["目标", "计划", "OKR", "愿景", "规划"],
            "精力管理": ["精力", "能量", "睡眠", "运动", "健康"],
            "心智提升": ["心智", "觉醒", "开悟", "境界", "智慧"],
            "自我认知": ["自我", "认知", "了解自己", "性格", "优势"]
        }
    },
    "经典阅读": {
        "keywords": ["读书", "阅读", "书籍", "书评", "书单", "推荐", "好书", "经典", "名著",
                    "文学", "哲学", "历史", "传记", "小说", "散文", "诗歌", "国学",
                    "论语", "孟子", "道德经", "老子", "庄子", "易经", "史记", "资治通鉴",
                    "红楼梦", "西游记", "三国演义", "水浒传", "四大名著", "金庸", "古龙"],
        "subcategories": {
            "书籍精华": ["精华", "总结", "笔记", "摘要", "提炼"],
            "阅读心得": ["心得", "感悟", "体会", "读后感"],
            "经典解读": ["解读", "解析", "阐释", "讲解"],
            "作者专题": ["作者", "作家", "专题", "研究"]
        }
    }
}

def calculate_category_score(title, description, category_data):
    """计算文章与分类的匹配分数"""
    text = (title + " " + description).lower()
    score = 0
    matched_keywords = []
    
    for keyword in category_data["keywords"]:
        if keyword.lower() in text:
            # 标题匹配权重更高
            if keyword.lower() in title.lower():
                score += 3
            else:
                score += 1
            matched_keywords.append(keyword)
    
    return score, matched_keywords

def calculate_subcategory_score(title, description, subcategory_keywords):
    """计算二级分类匹配分数"""
    text = (title + " " + description).lower()
    score = 0
    
    for keyword in subcategory_keywords:
        if keyword.lower() in text:
            if keyword.lower() in title.lower():
                score += 2
            else:
                score += 1
    
    return score

def classify_article(title, description):
    """对单篇文章进行分类"""
    if not title:
        return "待分类", "待分类", 0
    
    best_category = None
    best_score = 0
    category_scores = {}
    
    # 计算每个一级分类的得分
    for category_name, category_data in CATEGORY_SYSTEM.items():
        score, matched = calculate_category_score(title, description, category_data)
        category_scores[category_name] = {"score": score, "matched": matched}
        if score > best_score:
            best_score = score
            best_category = category_name
    
    if best_score == 0:
        return "待分类", "待分类", 0
    
    # 在最佳一级分类中选择最佳二级分类
    best_subcategory = None
    best_sub_score = 0
    
    if best_category and best_category in CATEGORY_SYSTEM:
        subcategories = CATEGORY_SYSTEM[best_category]["subcategories"]
        for sub_name, sub_keywords in subcategories.items():
            sub_score = calculate_subcategory_score(title, description, sub_keywords)
            if sub_score > best_sub_score:
                best_sub_score = sub_score
                best_subcategory = sub_name
    
    # 如果没有匹配的二级分类，选择默认的第一个
    if not best_subcategory and best_category in CATEGORY_SYSTEM:
        best_subcategory = list(CATEGORY_SYSTEM[best_category]["subcategories"].keys())[0]
    
    # 计算置信度
    confidence = min(100, int(best_score * 10 + best_sub_score * 5))
    if confidence < 30:
        confidence = int(confidence * 0.5)  # 低置信度文章标记
    
    return best_category, best_subcategory, confidence

def sanitize_filename(title):
    """清理文件名中的非法字符"""
    if not title:
        return "untitled"
    # 替换非法字符
    title = re.sub(r'[<>:"/\\|?*]', '_', title)
    title = re.sub(r'\s+', ' ', title).strip()
    # 限制长度
    if len(title) > 100:
        title = title[:100]
    return title

def create_markdown_file(article, category_1, category_2, confidence, output_base):
    """创建Obsidian格式的Markdown文件"""
    title = article.get('title', 'Untitled')
    url = article.get('url', '')
    description = article.get('description', '')
    created_date = article.get('created_date', '')
    
    # 确定保存路径
    category_map = {
        "AI技术": "01-AI技术",
        "知识管理": "02-知识管理",
        "职场成长": "03-职场成长",
        "毛选智慧": "04-毛选智慧",
        "兵法谋略": "05-兵法谋略",
        "认知思维": "06-认知思维",
        "效率方法": "07-效率方法",
        "技术开发": "08-技术开发",
        "内容创作": "09-内容创作",
        "企业管理": "10-企业管理",
        "投资理财": "11-投资理财",
        "行业洞察": "12-行业洞察",
        "个人成长": "13-个人成长",
        "经典阅读": "14-经典阅读",
        "待分类": "00-待复核"
    }
    
    folder = category_map.get(category_1, "00-待复核")
    output_dir = os.path.join(output_base, folder)
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成文件名
    safe_title = sanitize_filename(title)
    filename = f"{safe_title}.md"
    filepath = os.path.join(output_dir, filename)
    
    # 处理重复文件名
    counter = 1
    while os.path.exists(filepath):
        filename = f"{safe_title}_{counter}.md"
        filepath = os.path.join(output_dir, filename)
        counter += 1
    
    # 标记低置信度
    status = "✓" if confidence >= 70 else "⚠️ 待复核"
    
    # 构建Frontmatter
    frontmatter = f"""---
title: {title}
url: {url}
category_1: {category_1}
category_2: {category_2}
confidence: {confidence}%
created_date: {created_date}
status: {status}
---

# {title}

**原文链接**: [{url}]({url})

**分类**: {category_1} > {category_2}

**置信度**: {confidence}%

**收藏日期**: {created_date}

---

## 摘要

{description if description else '暂无描述'}

---

## 笔记


"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(frontmatter)
    
    return filepath

def main():
    # 路径配置
    input_csv = os.path.expanduser("~/.openclaw/workspace/cubox_v4_export/articles.csv")
    output_base = os.path.expanduser("~/Obsidian/Cubox-V4")
    
    # 创建待复核目录
    os.makedirs(os.path.join(output_base, "00-待复核"), exist_ok=True)
    
    # 统计信息
    stats = {
        "total": 0,
        "classified": 0,
        "low_confidence": 0,
        "by_category": {},
        "by_subcategory": {}
    }
    
    print("=" * 60)
    print("Cubox V4.0 智能分类器启动")
    print("=" * 60)
    
    # 读取并处理文章
    with open(input_csv, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        articles = list(reader)
    
    total = len(articles)
    print(f"共加载 {total} 篇文章")
    print("-" * 60)
    
    for i, article in enumerate(articles, 1):
        title = article.get('title', '')
        description = article.get('description', '')
        
        # 分类
        category_1, category_2, confidence = classify_article(title, description)
        
        # 创建Markdown文件
        filepath = create_markdown_file(article, category_1, category_2, confidence, output_base)
        
        # 更新统计
        stats["total"] += 1
        if category_1 != "待分类":
            stats["classified"] += 1
        if confidence < 70:
            stats["low_confidence"] += 1
        
        stats["by_category"][category_1] = stats["by_category"].get(category_1, 0) + 1
        sub_key = f"{category_1}>{category_2}"
        stats["by_subcategory"][sub_key] = stats["by_subcategory"].get(sub_key, 0) + 1
        
        # 每100篇报告进度
        if i % 100 == 0:
            print(f"处理进度: {i}/{total} ({i/total*100:.1f}%)")
    
    # 保存统计报告
    report_path = os.path.join(output_base, "_分类统计报告.md")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"""# Cubox V4.0 分类统计报告

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 总体统计

| 指标 | 数值 |
|------|------|
| 总文章数 | {stats['total']} |
| 已分类 | {stats['classified']} |
| 待复核(置信度<70%) | {stats['low_confidence']} |
| 分类成功率 | {stats['classified']/stats['total']*100:.1f}% |

## 一级分类分布

| 分类 | 数量 | 占比 |
|------|------|------|
""")
        
        sorted_categories = sorted(stats["by_category"].items(), key=lambda x: x[1], reverse=True)
        for cat, count in sorted_categories:
            f.write(f"| {cat} | {count} | {count/stats['total']*100:.1f}% |\n")
        
        f.write(f"""
## 二级分类TOP 20

| 分类路径 | 数量 |
|----------|------|
""")
        sorted_subcategories = sorted(stats["by_subcategory"].items(), key=lambda x: x[1], reverse=True)[:20]
        for sub, count in sorted_subcategories:
            f.write(f"| {sub} | {count} |\n")
        
        f.write(f"""
## 说明

- ✓ 标记: 置信度≥70%，分类结果可信
- ⚠️ 待复核: 置信度<70%，建议人工复核

## 分类体系

1. **AI技术**: 大模型应用、OpenClaw-Agent、Prompt工程、AI编程、AI产品、AI商业
2. **知识管理**: 笔记方法、阅读技巧、知识库搭建、学习科学、信息筛选
3. **职场成长**: 领导力、沟通表达、述职汇报、升职加薪、职场认知
4. **毛选智慧**: 矛盾论、实践论、战略思维、调查研究、群众路线
5. **兵法谋略**: 孙子兵法、做局布局、博弈论、竞争策略
6. **认知思维**: 批判性思维、逻辑推理、心理学、决策模型、心智模式
7. **效率方法**: SOP、ITIL、效率工具、项目管理、时间管理
8. **技术开发**: 系统设计、架构设计、开源项目、编程语言、DevOps
9. **内容创作**: 自媒体、短视频、文案写作、个人IP、内容策略
10. **企业管理**: 企业战略、组织建设、人才管理、企业文化、商业模式
11. **投资理财**: 股票投资、资产配置、风险管理、财报分析、宏观趋势
12. **行业洞察**: 供应链、SaaS、市场趋势、行业研究、竞争分析
13. **个人成长**: 习惯养成、目标管理、精力管理、心智提升、自我认知
14. **经典阅读**: 书籍精华、阅读心得、经典解读、作者专题
""")
    
    print("=" * 60)
    print("分类完成!")
    print(f"总文章数: {stats['total']}")
    print(f"已分类: {stats['classified']}")
    print(f"待复核: {stats['low_confidence']}")
    print(f"报告保存至: {report_path}")
    print("=" * 60)

if __name__ == "__main__":
    main()
