# Cubox全部文章自动化整理

## 📦 脚本信息

| 项目 | 详情 |
|------|------|
| **脚本名称** | cubox_all_articles_auto_classifier.py |
| **快捷命令** | cubox-auto |
| **保存位置** | `~/.openclaw/workspace/tools/` |
| **输出目录** | `~/Obsidian/Cubox-V4/` |
| **分类体系** | 14个一级主题，52个二级主题 |

## 🚀 使用方法

### 方式1：直接运行脚本
```bash
python3 ~/.openclaw/workspace/tools/cubox_all_articles_auto_classifier.py
```

### 方式2：使用快捷命令
```bash
# 先添加别名到 ~/.zshrc
echo 'alias cubox-auto="bash ~/.openclaw/workspace/tools/cubox-auto.sh"' >> ~/.zshrc
source ~/.zshrc

# 然后直接运行
cubox-auto
```

## ⏰ 设置定时自动更新

### 每周自动运行（推荐）
```bash
# 编辑 crontab
crontab -e

# 添加以下行（每周日凌晨2点自动运行）
0 2 * * 0 /usr/bin/python3 /Users/sunhongliang/.openclaw/workspace/tools/cubox_all_articles_auto_classifier.py >> /tmp/cubox_auto.log 2>&1
```

### 每月自动运行
```bash
# 每月1日凌晨2点运行
0 2 1 * * /usr/bin/python3 /Users/sunhongliang/.openclaw/workspace/tools/cubox_all_articles_auto_classifier.py >> /tmp/cubox_auto.log 2>&1
```

## 📁 分类体系

脚本使用以下14个一级主题和52个二级主题：

| 一级主题 | 二级主题 |
|----------|----------|
| AI技术 | 大模型应用、OpenClaw-Agent、Prompt工程、AI编程、AI产品、AI商业 |
| 知识管理 | 笔记方法、阅读技巧、知识库搭建、学习科学、信息筛选 |
| 职场成长 | 领导力、沟通表达、述职汇报、升职加薪、职场认知 |
| 毛选智慧 | 矛盾论、实践论、战略思维、调查研究、群众路线 |
| 兵法谋略 | 孙子兵法、做局布局、博弈论、竞争策略 |
| 认知思维 | 批判性思维、逻辑推理、心理学、决策模型、心智模式 |
| 效率方法 | SOP、ITIL、效率工具、项目管理、时间管理 |
| 技术开发 | 系统设计、架构设计、开源项目、编程语言、DevOps |
| 内容创作 | 自媒体、短视频、文案写作、个人IP、内容策略 |
| 企业管理 | 企业战略、组织建设、人才管理、企业文化、商业模式 |
| 投资理财 | 股票投资、资产配置、风险管理、财报分析、宏观趋势 |
| 行业洞察 | 供应链、SaaS、市场趋势、行业研究、竞争分析 |
| 个人成长 | 习惯养成、目标管理、精力管理、心智提升、自我认知 |
| 经典阅读 | 书籍精华、阅读心得、经典解读、作者专题 |

## 📊 输出结构

```
~/Obsidian/Cubox-V4/
├── 01-AI技术/
│   ├── 大模型应用/
│   ├── OpenClaw-Agent/
│   ├── Prompt工程/
│   ├── AI编程/
│   ├── AI产品/
│   └── AI商业/
├── 02-知识管理/
│   ├── 笔记方法/
│   ├── 阅读技巧/
│   └── ...
├── ...
├── 00-待复核/          # 置信度<70%的文章
└── _分类统计报告.md    # 分类统计报告
```

## 📝 每篇文章的Markdown格式

```markdown
---
title: 文章标题
url: 原文链接
category_1: AI技术
category_2: 大模型应用
confidence: 85%
created_date: 2026-01-25 05:02:43
word_count: 2500
status: ✓
---

# 文章标题

**分类**: AI技术 / 大模型应用  
**置信度**: 85%  
**收藏时间**: 2026-01-25 05:02:43  
**原文链接**: [链接](链接)

---

## 摘要

文章摘要...

---

## 笔记

<!-- 在这里添加你的阅读笔记和思考 -->
```

## ⚠️ 注意事项

1. **Cubox数据库**: 脚本会自动读取 `~/Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite`
2. **时间范围**: 默认处理最近90天（3个月）的文章
3. **置信度**: 置信度<70%的文章会被标记为"待复核"
4. **日志文件**: 运行日志保存在 `~/.openclaw/workspace/logs/cubox_auto_YYYYMMDD.log`

## 🔧 自定义配置

如需修改默认配置，可编辑脚本顶部的配置区域：

```python
# 修改时间范围（如改为最近30天）
def export_articles(days=30):  # 原为90

# 修改输出目录
OUTPUT_BASE = os.path.expanduser("~/Documents/MyNotes/Cubox")  # 原~/Obsidian/Cubox-V4
```

## 🐾 使用流程

```
1. 在Cubox中收藏文章（日常使用）
         ↓
2. 定期运行 cubox-auto（每周/每月）
         ↓
3. 检查 00-待复核/ 文件夹，人工确认
         ↓
4. 在Obsidian中阅读已分类的文章
         ↓
5. 在笔记区添加自己的思考和笔记
```

---

**创建时间**: 2026-03-01  
**版本**: V4.0
