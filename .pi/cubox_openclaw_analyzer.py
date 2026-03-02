#!/usr/bin/env python3
"""
Cubox OpenClaw/Agent 文章深度学习总结
生成结构化 Obsidian 笔记
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# 文章分类标签
CATEGORIES = {
    'openclaw_deploy': '⚡ OpenClaw 部署',
    'openclaw_skill': '🛠️ OpenClaw Skills',
    'agent_theory': '🤖 Agent 理论',
    'agent_practice': '🔧 Agent 实战',
    'integration': '🔗 平台集成',
    'architecture': '🏗️ 架构设计',
    'alternative': '📦 替代方案',
    'api_model': '🧠 API与模型'
}

class CuboxAnalyzer:
    def __init__(self):
        self.db_path = Path.home() / "Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite"
        self.articles = []
        
    def fetch_openclaw_articles(self):
        """获取OpenClaw相关文章"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        query = """
        SELECT ZTITLE, ZURL, ZDESC, ZCONTENT, 
               datetime(ZCREATEDATE + 978307200, 'unixepoch') as created_date
        FROM ZBOOKMARK 
        WHERE LOWER(ZTITLE) LIKE '%openclaw%' 
           OR LOWER(ZTITLE) LIKE '%claw%'
           OR LOWER(ZTITLE) LIKE '%agent%'
           OR LOWER(ZTITLE) LIKE '%智能体%'
           OR LOWER(ZTITLE) LIKE '%mcp%'
           OR LOWER(ZTITLE) LIKE '%skill%'
           OR LOWER(ZDESC) LIKE '%openclaw%'
           OR LOWER(ZDESC) LIKE '%agent%'
        ORDER BY ZCREATEDATE DESC
        """
        
        cursor.execute(query)
        self.articles = cursor.fetchall()
        conn.close()
        
        return self.articles
    
    def categorize_article(self, title, desc):
        """智能分类文章"""
        title_lower = title.lower()
        desc_lower = (desc or '').lower()
        text = title_lower + ' ' + desc_lower
        
        if any(k in text for k in ['部署', '安装', '搭建', '教程', '指南', '从零']):
            return 'openclaw_deploy'
        elif any(k in text for k in ['skill', 'skills', '插件', '技能', '自我修复']):
            return 'openclaw_skill'
        elif any(k in text for k in ['工作流', 'workflow', '工作流改造', '流程']):
            return 'agent_practice'
        elif any(k in text for k in ['agent理论', '智能体理论', 'agent secret', '自动化革命']):
            return 'agent_theory'
        elif any(k in text for k in ['接入', '集成', '微信', '飞书', 'discord', '对接']):
            return 'integration'
        elif any(k in text for k in ['架构', 'gateway', '源码', '揭秘', '设计']):
            return 'architecture'
        elif any(k in text for k in ['平替', '替代', 'zeroclaw', '其他']):
            return 'alternative'
        elif any(k in text for k in ['api', '模型', 'glm', 'gpt', 'claude']):
            return 'api_model'
        else:
            return 'openclaw_deploy'  # 默认分类
    
    def generate_summary(self):
        """生成文章总结"""
        if not self.articles:
            self.fetch_openclaw_articles()
        
        categorized = defaultdict(list)
        
        for article in self.articles:
            title, url, desc, content, created = article
            category = self.categorize_article(title, desc)
            categorized[category].append({
                'title': title,
                'url': url,
                'desc': desc or '',
                'created': created
            })
        
        return categorized


def generate_obsidian_notes():
    """生成Obsidian结构化笔记"""
    
    analyzer = CuboxAnalyzer()
    categorized = analyzer.generate_summary()
    
    # 主索引笔记
    index_content = f"""# Cubox OpenClaw & Agent 智能体知识库

> 自动生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}
> 文章来源: Cubox收藏
> 文章总数: {sum(len(v) for v in categorized.values())} 篇

---

## 📊 知识结构总览

```mermaid
mindmap
  root((OpenClaw & Agent))
    部署实践
      极简部署
      服务器部署
      Docker部署
    核心概念
      Agent理论
      工作流
      Skills
    平台集成
      飞书
      Discord
      微信
    架构设计
      Gateway模式
      Skills系统
      记忆系统
```

---

## 📚 分类索引

"""
    
    # 生成分类链接
    for cat_key, cat_name in CATEGORIES.items():
        count = len(categorized.get(cat_key, []))
        if count > 0:
            index_content += f"- [[{cat_name.replace(' ', '_').replace('⚡', '').replace('🛠️', '').replace('🤖', '').replace('🔧', '').replace('🔗', '').replace('🏗️', '').replace('📦', '').replace('🧠', '').strip()}|{cat_name}]] ({count} 篇)\n"
    
    index_content += """
---

## 🎯 学习路径推荐

### 初学者路径
1. [[OpenClaw_部署实践|📖 部署基础]] - 从零开始部署
2. [[OpenClaw_核心概念|📖 核心概念]] - 理解Agent理念
3. [[OpenClaw_第一个Skill|🛠️ 开发第一个Skill]]

### 进阶者路径
1. [[OpenClaw_架构设计|🏗️ 深入架构]]
2. [[OpenClaw_平台集成|🔗 多平台集成]]
3. [[Agent_工作流改造|🔧 工作流实战]]

---

## 💡 核心洞察

### 1. OpenClaw 是什么？
OpenClaw 是一个开源的 AI 智能网关，让普通人也能拥有个人 AI 助手。核心特点：
- **本地优先**: 数据隐私可控
- **多平台**: 支持飞书、Discord、Telegram、微信等
- **Skills系统**: 可扩展的功能插件
- **开源免费**: 社区驱动发展

### 2. Agent vs 工作流
- **工作流(Workflow)**: 预定义的步骤序列，固定流程
- **Agent(智能体)**: 能感知环境、自主决策、执行动作

### 3. 关键成功要素
- 清晰的任务边界定义
- 完善的记忆系统
- 可靠的工具调用(Skills)
- 持续的学习优化

---

## 📈 文章时间线

"""
    
    # 添加时间线
    all_articles = []
    for cat_articles in categorized.values():
        all_articles.extend(cat_articles)
    
    all_articles.sort(key=lambda x: x['created'], reverse=True)
    
    for article in all_articles[:10]:  # 最近10篇
        index_content += f"- **{article['created'][:10]}** - {article['title'][:50]}...\n"
    
    # 保存主索引
    vault_path = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox导入"
    vault_path.mkdir(parents=True, exist_ok=True)
    
    with open(vault_path / "OpenClaw_Agent_知识库.md", 'w', encoding='utf-8') as f:
        f.write(index_content)
    
    print(f"✅ 主索引笔记已生成: {vault_path / 'OpenClaw_Agent_知识库.md'}")
    
    # 生成分类详细笔记
    for cat_key, cat_name in CATEGORIES.items():
        if cat_key in categorized and categorized[cat_key]:
            generate_category_note(vault_path, cat_name, categorized[cat_key])
    
    return vault_path


def generate_category_note(vault_path, category_name, articles):
    """生成分类详细笔记"""
    
    safe_name = category_name.replace('⚡ ', '').replace('🛠️ ', '').replace('🤖 ', '').replace('🔧 ', '').replace('🔗 ', '').replace('🏗️ ', '').replace('📦 ', '').replace('🧠 ', '').replace(' ', '_')
    
    content = f"""# {category_name}

> 文章数量: {len(articles)} 篇
> 最后更新: {datetime.now().strftime('%Y-%m-%d')}

---

## 📑 文章列表

"""
    
    for i, article in enumerate(articles, 1):
        content += f"""### {i}. {article['title']}

- **原文链接**: [{article['url'][:60]}...]({article['url']})
- **收藏时间**: {article['created']}
- **摘要**: {article['desc'][:200] if article['desc'] else '暂无摘要'}...

---

"""
    
    # 添加深度学习总结框架
    content += f"""## 🧠 深度学习总结框架

### 核心概念提取
```
待填写：
- 核心定义:
- 关键原理:
- 适用场景:
```

### 实践要点
```
待填写：
- 操作步骤:
- 注意事项:
- 常见问题:
```

### 个人理解 & 联想
```
待填写：
- 与已有知识的关联:
- 实践中的应用想法:
- 待验证的假设:
```

### 行动清单
- [ ] 阅读完所有文章
- [ ] 提取可复用的代码/配置
- [ ] 实践至少一个案例
- [ ] 记录实践心得

---

## 🔗 相关链接

- [[OpenClaw_Agent_知识库|📚 返回知识库主页]]

"""
    
    with open(vault_path / f"{safe_name}.md", 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ 分类笔记已生成: {safe_name}.md ({len(articles)} 篇)")


if __name__ == '__main__':
    print("🔍 正在分析 Cubox 中的 OpenClaw/Agent 文章...")
    vault_path = generate_obsidian_notes()
    print(f"\n📁 所有笔记已保存到: {vault_path}")
    print("\n📝 生成的文件:")
    print("  - OpenClaw_Agent_知识库.md (主索引)")
    print("  - 各分类详细笔记 (.md)")
