#!/usr/bin/env python3
"""
Obsidian 其他文章智能重新分类
将"其他文章"中的内容精确分类到现有主题，消除"其他"类别
"""

import os
import re
import shutil
from pathlib import Path
from collections import defaultdict

class OtherArticlesReclassifier:
    def __init__(self):
        self.base_path = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库/Cubox 导入/🤖 智能分类"
        self.other_articles_path = self.base_path / "📄 其他文章"
        
        # 主题映射规则（精确匹配）
        self.topic_rules = {
            '📖 学习与阅读': [
                '读书', '阅读', '书单', '书籍', '学习', '知识', '笔记', '图书',
                '纳瓦尔宝典', '学习方法', '知识网络', '读书笔记'
            ],
            '🤖 AI 与大模型': [
                'ai', 'gpt', 'claude', 'llm', '大模型', 'notebooklm', 'qwen',
                'seedance', 'trae', 'skills', '技能', '智能体', '生成式'
            ],
            '📝 Obsidian 与笔记': [
                'obsidian', '笔记', '标签', '知识管理', 'excalidraw', 'logseq',
                'notion', 'notebook', '第二大脑'
            ],
            '💻 编程开发': [
                'python', 'javascript', '代码', 'github', 'api', 'docker',
                'linux', 'macos', 'excel', '函数', '编程', '开发', '部署',
                'openvpn', 'vpn', 'cloudflare', 'tunnel'
            ],
            '🖥️ NAS 与工具': [
                'nas', '群晖', '飞牛', 'os', '小雅', '观影', '下载',
                '迅雷', 'qnap', 'unraid', '服务器', '远程访问'
            ],
            '🧠 认知与心理': [
                '认知', '心理', '思维', '成长', '自我提升', '心态',
                '情绪', '心智', '习惯', '自律'
            ],
            '💼 职场与管理': [
                '职场', '管理', '项目经理', '企业', '内控', '审计',
                '向上管理', '领导力', '团队协作', '麦肯锡'
            ],
            '⚙️ 流程管理': [
                '流程', 'sop', '标准', '规范', '制度', '指引',
                '操作手册', '工作流'
            ],
            '📊 汇报与演示': [
                '汇报', 'ppt', '演示', 'powerpoint', '图表',
                '可视化', '展示', '演讲'
            ],
            '📱 产品与运营': [
                '产品', '运营', '用户增长', '获客', '客户',
                '转化', '留存', '私域'
            ],
            '🚀 创业与商业': [
                '创业', '商业', '赚钱', '副业', '一人公司',
                '自由职业', '变现', '闭环'
            ],
            '💬 人性与沟通': [
                '沟通', '人际关系', '相处', '社交', '人脉',
                '人情世故', '说话', '表达'
            ],
            '🌐 系统思维': [
                '系统', '框架', '结构', '模型', '方法论',
                '思维方式', '底层逻辑'
            ],
            '🎯 逻辑思维': [
                '逻辑', '思维', '分析', '推理', '归纳',
                '演绎', '结构化'
            ],
            '🎭 谋略与权术': [
                '谋略', '策略', '博弈', '权衡', '决策',
                '布局', '破局'
            ],
            '📗 孙子兵法': [
                '孙子兵法', '兵法', '战略', '战术',
                '三十六计', '谋略'
            ],
            '📕 毛选与战略': [
                '毛选', '矛盾论', '实践论', '持久战',
                '战略', '战术'
            ],
            '📜 资治通鉴与历史': [
                '历史', '资治通鉴', '史记', '汉书',
                '历史人物', '历史事件'
            ],
            '🏢 组织与 HR': [
                '组织', 'hr', '人力', '招聘', '绩效',
                '薪酬', '员工', '团队建设'
            ],
            '📦 供应链': [
                '供应链', '采购', '物流', '仓储',
                '库存', '供应商'
            ],
            '🔍 底层逻辑': [
                '底层逻辑', '本质', '原理', '规律',
                '第一性原理'
            ],
            '🤖 扣子 Coze': [
                'coze', '扣子', '字节', '豆包',
                'seedance', '即梦'
            ],
            '⚡ OpenClaw': [
                'openclaw', 'claw', 'gateway', 'skill',
                'mcp', '飞书', 'telegram', 'discord'
            ],
        }
        
        # 统计
        self.stats = defaultdict(int)
    
    def classify_article(self, title):
        """根据标题智能分类文章"""
        title_lower = title.lower()
        
        # 计算每个主题的匹配分数
        topic_scores = {}
        
        for topic, keywords in self.topic_rules.items():
            score = 0
            for keyword in keywords:
                if keyword.lower() in title_lower:
                    score += 1
                    if title_lower.startswith(keyword.lower()):
                        score += 2
            
            if score > 0:
                topic_scores[topic] = score
        
        if topic_scores:
            return max(topic_scores.items(), key=lambda x: x[1])[0]
        
        # 兜底策略
        if any(word in title_lower for word in ['book', 'read', '学习', '知识']):
            return '📖 学习与阅读'
        elif any(word in title_lower for word in ['ai', '智能', '模型', 'gpt']):
            return '🤖 AI 与大模型'
        elif any(word in title_lower for word in ['code', '编程', '开发', '程序']):
            return '💻 编程开发'
        elif any(word in title_lower for word in ['工作', '职场', '管理', '领导']):
            return '💼 职场与管理'
        elif any(word in title_lower for word in ['思维', '思考', '逻辑']):
            return '🧠 认知与心理'
        elif any(word in title_lower for word in ['赚钱', '创业', '商业', '生意']):
            return '🚀 创业与商业'
        
        return '📖 学习与阅读'
    
    def reclassify_all(self, dry_run=True):
        """重新分类所有其他文章"""
        
        if not self.other_articles_path.exists():
            print(f"❌ 其他文章文件夹不存在")
            return
        
        articles = list(self.other_articles_path.glob("*.md"))
        
        print(f"📊 发现 {len(articles)} 篇文章需要重新分类")
        print()
        
        move_plan = defaultdict(list)
        
        for article in articles:
            title = article.stem
            topic = self.classify_article(title)
            move_plan[topic].append(article)
        
        print("📋 分类计划:")
        print()
        
        for topic, articles in sorted(move_plan.items(), key=lambda x: len(x[1]), reverse=True):
            print(f"{topic}: {len(articles)} 篇")
            for art in articles[:3]:
                print(f"  - {art.stem[:50]}...")
            if len(articles) > 3:
                print(f"  ... 还有 {len(articles)-3} 篇")
            print()
        
        if dry_run:
            print("=" * 50)
            print("🔍 预览模式 - 未实际移动文件")
            print("=" * 50)
            print()
            print(f"总计: {len(articles)} 篇文章将被分类到 {len(move_plan)} 个主题")
            print()
            print("如需实际执行，请告诉我 '确认执行'")
            return move_plan
        
        # 实际执行
        print("=" * 50)
        print("🚀 开始重新分类...")
        print("=" * 50)
        print()
        
        moved_count = 0
        
        for topic, articles in move_plan.items():
            target_folder = self.base_path / topic
            target_folder.mkdir(exist_ok=True)
            
            for article in articles:
                try:
                    shutil.move(str(article), str(target_folder / article.name))
                    moved_count += 1
                    self.stats[topic] += 1
                except Exception as e:
                    print(f"❌ 移动失败 {article.name}: {e}")
        
        print()
        print("✅ 重新分类完成!")
        print(f"   共移动 {moved_count} 篇文章")
        print()
        print("📊 分类统计:")
        for topic, count in sorted(self.stats.items(), key=lambda x: x[1], reverse=True):
            print(f"   {topic}: {count} 篇")
        
        # 检查其他文章文件夹是否为空
        remaining = list(self.other_articles_path.glob("*.md"))
        if len(remaining) == 0:
            print()
            print("🎉 其他文章文件夹已清空!")
            print("   所有文章都已精确分类")
        else:
            print()
            print(f"⚠️  其他文章文件夹还有 {len(remaining)} 篇文章")
        
        return self.stats


def main():
    import sys
    
    reclassifier = OtherArticlesReclassifier()
    
    # 检查是否有 --execute 参数
    dry_run = "--execute" not in sys.argv
    
    print("=" * 60)
    print("📄 Obsidian 其他文章智能重新分类")
    print("=" * 60)
    print()
    
    result = reclassifier.reclassify_all(dry_run=dry_run)


if __name__ == '__main__':
    main()
