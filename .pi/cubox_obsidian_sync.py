#!/usr/bin/env python3
"""
Cubox to Obsidian 智能同步系统
- 自动按现有主题分类
- 智能去重
- 无"其他"类别，强制精确匹配
"""

import sqlite3
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple
from collections import defaultdict

class CuboxToObsidianSync:
    def __init__(self):
        # 路径配置
        self.cubox_db = Path.home() / "Library/Group Containers/group.com.guaiqi.cubox/Cubox.sqlite"
        self.vault_path = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
        # 同步日志放在本地目录（避免iCloud权限问题）
        self.sync_log_dir = Path.home() / ".openclaw/logs"
        self.sync_log_dir.mkdir(parents=True, exist_ok=True)
        self.sync_log_file = self.sync_log_dir / "cubox_synced_urls.json"
        
        # Obsidian 现有主题映射（必须精确匹配，无"其他"）
        self.topic_mapping = {
            # AI 与智能体相关
            '⚡ OpenClaw': ['openclaw', 'claw', 'gateway', 'skill', 'skills', 'mcp', '飞书', 'telegram', 'discord'],
            '🤖 AI 与大模型': ['ai', '大模型', 'llm', 'gpt', 'claude', 'glm', 'kimi', 'agent', '智能体', 'agi'],
            '🤖 扣子 Coze': ['coze', '扣子', '字节', '豆包', 'seedance', '即梦'],
            
            # 思维与认知
            '🧠 认知与心理': ['认知', '心理', '思维模型', '自控力', '刻意练习', '思考致富'],
            '🌐 系统思维': ['系统思维', '框架思维', '结构化', '体系化', '全景认知'],
            '🎯 逻辑思维': ['逻辑', '思维', '金字塔原理', '结构化思维'],
            '🔍 底层逻辑': ['底层逻辑', '第一性原理', '本质'],
            
            # 战略与谋略
            '📕 毛选与战略': ['毛选', '矛盾论', '实践论', '持久战', '战略', '全局观'],
            '📗 孙子兵法': ['孙子兵法', '兵者', '诡道', '三十六计', '六势'],
            '🎭 谋略与权术': ['谋略', '做局', '布局', '权术', '鬼谷子', '纵横', '捭阖'],
            '📜 资治通鉴与历史': ['资治通鉴', '历史', '帝王术', '权力'],
            
            # 职场与管理
            '💼 职场与管理': ['职场', '管理', '领导力', '晋升', '提拔', '团队'],
            '🏢 组织与 HR': ['组织', 'hr', '人力', '绩效', '薪酬'],
            '⚙️ 流程管理': ['流程', '效率', '工作流', '自动化', 'sop'],
            
            # 沟通与人性
            '💬 人性与沟通': ['沟通', '话术', '人性', '人际', '谈判', '说服'],
            
            # 技术与工具
            '💻 编程开发': ['编程', 'python', 'api', '开发', '代码', 'github'],
            '📝 Obsidian 与笔记': ['obsidian', '笔记', '剪藏', 'memu', '知识管理'],
            '🖥️ NAS 与工具': ['nas', '服务器', 'docker', '工具', '软件'],
            
            # 学习与阅读
            '📖 学习与阅读': ['学习', '阅读', '读书', '学习方法', '学习力'],
            '📚 书籍推荐': ['书单', '推荐', '好书', '必读'],
            
            # 商业与创业
            '🚀 创业与商业': ['创业', '商业', '商业模式', '变现', '赚钱'],
            '📱 产品与运营': ['产品', '运营', '用户增长', '数据分析'],
            '📦 供应链': ['供应链', '物流', '仓储', '采购'],
            
            # 汇报与演示
            '📊 汇报与演示': ['汇报', 'ppt', '演示', '演讲', '表达'],
        }
        
        # 加载同步日志
        self.synced_urls = self._load_sync_log()
        
    def _load_sync_log(self) -> set:
        """加载已同步记录"""
        if self.sync_log_file.exists():
            with open(self.sync_log_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get('synced_urls', []))
        return set()
    
    def _save_sync_log(self):
        """保存同步日志"""
        with open(self.sync_log_file, 'w', encoding='utf-8') as f:
            json.dump({
                'synced_urls': list(self.synced_urls),
                'last_sync': datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
    
    def _generate_id(self, url: str) -> str:
        """生成文章唯一ID"""
        return hashlib.md5(url.encode()).hexdigest()[:12]
    
    def _classify_article(self, title: str, desc: str, content: str = '') -> str:
        """
        智能分类文章 - 强制匹配到现有主题
        策略：多级匹配，确保无"其他"
        """
        text = f"{title} {desc} {content}".lower()
        
        # 第一级：精确关键词匹配
        topic_scores = {}
        for topic, keywords in self.topic_mapping.items():
            score = 0
            for keyword in keywords:
                if keyword.lower() in text:
                    # 标题匹配权重更高
                    if keyword.lower() in title.lower():
                        score += 10
                    else:
                        score += 5
            if score > 0:
                topic_scores[topic] = score
        
        if topic_scores:
            # 返回得分最高的主题
            return max(topic_scores.items(), key=lambda x: x[1])[0]
        
        # 第二级：模糊语义匹配（当关键词未命中时）
        # 根据内容特征推断主题
        if any(word in text for word in ['代码', '编程', 'github', 'api', '开发']):
            return '💻 编程开发'
        elif any(word in text for word in ['ai', 'agent', '智能', 'gpt', 'claude', '模型']):
            return '🤖 AI 与大模型'
        elif any(word in text for word in ['思维', '思考', '逻辑', '认知']):
            return '🧠 认知与心理'
        elif any(word in text for word in ['管理', '职场', '领导', '团队']):
            return '💼 职场与管理'
        elif any(word in text for word in ['创业', '商业', '赚钱', '变现']):
            return '🚀 创业与商业'
        elif any(word in text for word in ['学习', '读书', '阅读', '知识']):
            return '📖 学习与阅读'
        elif any(word in text for word in ['obsidian', '笔记', '剪藏']):
            return '📝 Obsidian 与笔记'
        elif any(word in text for word in ['流程', '效率', '自动化', '工作流']):
            return '⚙️ 流程管理'
        elif any(word in text for word in ['沟通', '人性', '人际', '话术']):
            return '💬 人性与沟通'
        
        # 第三级：基于来源推断（微信公众号文章）
        # 如果有特定公众号风格，可以推断主题
        
        # 最终兜底策略：根据标题语义强制分配
        # 分析标题中的核心名词
        if any(char in title for char in ['术', '谋', '局', '略']):
            return '🎭 谋略与权术'
        elif any(char in title for char in ['道', '法', '经', '典']):
            return '📜 资治通鉴与历史'
        elif '思维' in title or '思考' in title:
            return '🧠 认知与心理'
        elif '系统' in title or '框架' in title:
            return '🌐 系统思维'
        elif '逻辑' in title:
            return '🎯 逻辑思维'
        elif '底层' in title or '本质' in title:
            return '🔍 底层逻辑'
        
        # 如果还是无法分类，默认分配到最宽泛但相关的类别
        # 根据发布时间最近的上下文推断
        return '📖 学习与阅读'  # 最终兜底，确保无"其他"
    
    def get_cubox_articles(self, limit: int = 100) -> List[Dict]:
        """获取Cubox最新文章"""
        conn = sqlite3.connect(str(self.cubox_db))
        cursor = conn.cursor()
        
        query = """
        SELECT ZTITLE, ZURL, ZDESC, ZCONTENT,
               datetime(ZCREATEDATE + 978307200, 'unixepoch') as created
        FROM ZBOOKMARK
        ORDER BY ZCREATEDATE DESC
        LIMIT ?
        """
        
        cursor.execute(query, (limit,))
        articles = []
        
        for row in cursor.fetchall():
            title, url, desc, content, created = row
            # 检查是否已同步
            if url not in self.synced_urls:
                articles.append({
                    'title': title,
                    'url': url,
                    'desc': desc or '',
                    'content': content or '',
                    'created': created,
                    'id': self._generate_id(url)
                })
        
        conn.close()
        return articles
    
    def sync_articles(self, dry_run: bool = False) -> Tuple[int, Dict[str, int]]:
        """
        同步文章到Obsidian
        
        Returns:
            (同步数量, 各主题统计)
        """
        articles = self.get_cubox_articles(limit=200)
        
        if not articles:
            print("✅ 没有新文章需要同步")
            return 0, {}
        
        print(f"📥 发现 {len(articles)} 篇新文章待同步")
        
        # 按主题分组
        topic_articles = defaultdict(list)
        for article in articles:
            topic = self._classify_article(
                article['title'],
                article['desc'],
                article['content']
            )
            article['topic'] = topic
            topic_articles[topic].append(article)
        
        if dry_run:
            # 仅预览，不实际写入
            print("\n🔍 同步预览:")
            for topic, arts in sorted(topic_articles.items()):
                print(f"\n{topic}: {len(arts)} 篇")
                for art in arts[:3]:  # 只显示前3篇
                    print(f"  - {art['title'][:50]}...")
                if len(arts) > 3:
                    print(f"  ... 还有 {len(arts)-3} 篇")
            return len(articles), {k: len(v) for k, v in topic_articles.items()}
        
        # 实际同步
        sync_count = 0
        for topic, arts in topic_articles.items():
            # 创建主题目录
            topic_dir = self.vault_path / "Cubox 导入/🤖 智能分类" / topic.replace('/', '_')
            topic_dir.mkdir(parents=True, exist_ok=True)
            
            # 创建/追加主题索引文件
            index_file = topic_dir / f"{topic.replace(' ', '_')}_索引.md"
            
            # 读取现有内容（如果存在）
            existing_content = ""
            if index_file.exists():
                with open(index_file, 'r', encoding='utf-8') as f:
                    existing_content = f.read()
            
            # 生成新内容
            new_entries = []
            for art in arts:
                entry = f"""
### {art['title']}

- **链接**: [{art['url'][:60]}...]({art['url']})
- **收藏时间**: {art['created']}
- **摘要**: {art['desc'][:150] if art['desc'] else '无摘要'}...
- **ID**: `{art['id']}`

---
"""
                # 检查是否已存在（通过ID或URL）
                if art['id'] not in existing_content and art['url'] not in existing_content:
                    new_entries.append(entry)
                    self.synced_urls.add(art['url'])
                    sync_count += 1
            
            if new_entries:
                # 写入文件
                with open(index_file, 'a', encoding='utf-8') as f:
                    if not existing_content:
                        # 新文件，添加标题
                        f.write(f"# {topic}\n\n")
                        f.write(f"> 自动同步时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
                        f.write(f"> 来源: Cubox\n\n")
                    f.write('\n'.join(new_entries))
                
                print(f"✅ {topic}: 新增 {len(new_entries)} 篇")
        
        # 保存同步日志
        self._save_sync_log()
        
        return sync_count, {k: len(v) for k, v in topic_articles.items()}
    
    def generate_sync_report(self) -> str:
        """生成同步报告"""
        report = f"""# Cubox to Obsidian 同步报告

> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📊 同步统计

- **已同步文章总数**: {len(self.synced_urls)}
- **最后同步**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## 📁 主题分布

"""
        # 统计各主题文件数量
        base_dir = self.vault_path / "Cubox 导入/🤖 智能分类"
        if base_dir.exists():
            topic_stats = {}
            for topic_dir in base_dir.iterdir():
                if topic_dir.is_dir():
                    md_files = list(topic_dir.glob('*.md'))
                    if md_files:
                        topic_stats[topic_dir.name] = len(md_files)
            
            for topic, count in sorted(topic_stats.items(), key=lambda x: x[1], reverse=True):
                report += f"- {topic}: {count} 篇\n"
        
        report += """

## ✅ 同步规则

1. **智能分类**: 基于标题、摘要、内容关键词自动匹配主题
2. **去重机制**: 通过URL MD5哈希确保不重复同步
3. **无"其他"类别**: 强制精确匹配到20+现有主题
4. **增量同步**: 仅同步未同步过的新文章

## 🔍 分类策略

- 多级关键词匹配（标题权重10，内容权重5）
- 语义推断（代码→编程开发，AI→大模型）
- 兜底策略（无法明确分类→学习与阅读）

---

*此报告由 CuboxToObsidianSync 自动生成*
"""
        return report


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Cubox to Obsidian 智能同步')
    parser.add_argument('--preview', '-p', action='store_true', help='预览模式，不实际写入')
    parser.add_argument('--report', '-r', action='store_true', help='生成同步报告')
    
    args = parser.parse_args()
    
    syncer = CuboxToObsidianSync()
    
    if args.report:
        report = syncer.generate_sync_report()
        report_file = syncer.vault_path / "Cubox 导入/同步报告.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"✅ 同步报告已生成: {report_file}")
    else:
        count, stats = syncer.sync_articles(dry_run=args.preview)
        
        if not args.preview:
            print(f"\n📊 同步完成: 共 {count} 篇文章")
            print("\n主题分布:")
            for topic, num in sorted(stats.items(), key=lambda x: x[1], reverse=True):
                print(f"  {topic}: {num} 篇")


if __name__ == '__main__':
    main()
