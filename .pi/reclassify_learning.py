#!/usr/bin/env python3
"""
智能重分类系统
将"学习与阅读"主题下的文章重新分类到更精准的主题
确保无"其他"类别产生
"""

import os
import re
import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime

class ArticleReclassifier:
    def __init__(self):
        self.vault_path = Path.home() / "Library/Mobile Documents/iCloud~md~obsidian/Documents/认知笔记库"
        self.source_dir = self.vault_path / "Cubox 导入/🤖 智能分类/📖 学习与阅读"
        
        # 目标主题及其精确关键词映射
        self.topic_keywords = {
            '🧠 认知与心理': {
                'weight': 100,
                'keywords': [
                    '认知', '心理学', '思维模型', '心智', '大脑', '记忆', '学习力',
                    '专注力', '自控力', '习惯养成', '心流', '刻意练习', '深度工作',
                    '思维模式', '认知升级', '心理', '行为', '潜意识', '元认知',
                    '思考致富', '终身成长', '成长型思维', '固定型思维'
                ]
            },
            '🌐 系统思维': {
                'weight': 95,
                'keywords': [
                    '系统思维', '系统思考', '框架', '体系', '全景', '整体',
                    '复杂系统', '反馈回路', '增强回路', '调节回路', '系统动力学',
                    '结构化', '体系化', '全局观', '顶层设计', '架构设计'
                ]
            },
            '🎯 逻辑思维': {
                'weight': 90,
                'keywords': [
                    '逻辑', '推理', '论证', '金字塔原理', '结构化思维', '批判性思维',
                    '演绎', '归纳', '类比', '逻辑谬误', '思维导图', 'MECE',
                    '第一性原理', '底层逻辑', '本质'
                ]
            },
            '💼 职场与管理': {
                'weight': 85,
                'keywords': [
                    '职场', '工作', '职业', '晋升', '提拔', '领导', '管理',
                    '团队协作', '项目管理', '工作效率', '时间管理', '职业规划',
                    '向上管理', '跨部门协作', '绩效考核', '年终总结', '述职',
                    '项目经理', '产品经理', '负责人', '主管', '总监'
                ]
            },
            '⚙️ 流程管理': {
                'weight': 80,
                'keywords': [
                    '流程', 'SOP', '标准化', '自动化', '效率', '工作流',
                    '系统化管理', '流程优化', '闭环', 'checklist', '清单',
                    '方法论', '最佳实践', '模板', '规范', '制度'
                ]
            },
            '📕 毛选与战略': {
                'weight': 75,
                'keywords': [
                    '毛选', '毛泽东', '矛盾论', '实践论', '持久战', '战略',
                    '全局观', '主要矛盾', '次要矛盾', '调查研究', '实事求是',
                    '群众路线', '独立自主', '根据地', '统一战线', '武装斗争'
                ]
            },
            '🤖 AI 与大模型': {
                'weight': 70,
                'keywords': [
                    'AI', '人工智能', '大模型', 'GPT', 'Claude', 'ChatGPT',
                    '机器学习', '深度学习', '神经网络', '提示词', 'Prompt',
                    'AIGC', '生成式AI', '智能体', 'Agent', 'LLM'
                ]
            },
            '📝 Obsidian 与笔记': {
                'weight': 65,
                'keywords': [
                    'Obsidian', '笔记', '知识管理', '第二大脑', 'PARA',
                    'Zettelkasten', '卡片盒', '双链笔记', '知识图谱',
                    '剪藏', '稍后读', 'Readwise', 'Cubox', 'Flomo',
                    '知识库', '知识体系', '信息整理'
                ]
            },
            '💻 编程开发': {
                'weight': 60,
                'keywords': [
                    '编程', '代码', 'Python', 'JavaScript', '开发',
                    'GitHub', 'API', '算法', '数据结构', '系统设计',
                    '数据库', '前端', '后端', '全栈', 'DevOps'
                ]
            },
            '📗 孙子兵法': {
                'weight': 55,
                'keywords': [
                    '孙子兵法', '孙武', '三十六计', '兵者', '诡道',
                    '上兵伐谋', '知己知彼', '百战不殆', '兵不厌诈',
                    '谋略', '计策', '战术', '战略'
                ]
            },
            '🎭 谋略与权术': {
                'weight': 50,
                'keywords': [
                    '谋略', '权术', '权谋', '做局', '布局', '破局',
                    '鬼谷子', '纵横', '捭阖', '人心', '人性', '博弈',
                    '制衡', '势力', '结盟', '分化'
                ]
            },
            '💬 人性与沟通': {
                'weight': 45,
                'keywords': [
                    '沟通', '表达', '说服', '谈判', '话术', '情商',
                    '人际关系', '社交', '影响力', '共情', '倾听',
                    '反馈', '非暴力沟通', '关键对话', '高难度谈话'
                ]
            },
            '🚀 创业与商业': {
                'weight': 40,
                'keywords': [
                    '创业', '商业', '商业模式', '变现', '赚钱', '副业',
                    '一人公司', '超级个体', '个人IP', '自由职业',
                    '商机', '市场', '用户', '产品', '增长'
                ]
            },
            '📊 汇报与演示': {
                'weight': 35,
                'keywords': [
                    '汇报', 'PPT', '演示', '演讲', '表达', '展示',
                    '年终总结', '述职报告', '工作汇报', '项目汇报',
                    'Keynote', 'Slide', '图表', '数据可视化'
                ]
            },
            '🖥️ NAS 与工具': {
                'weight': 30,
                'keywords': [
                    'NAS', '服务器', 'Docker', '自建', '私有云',
                    '群晖', 'Synology', '飞牛OS', 'HomeLab',
                    '工具', '软件', '效率工具', '插件'
                ]
            },
            '📜 资治通鉴与历史': {
                'weight': 25,
                'keywords': [
                    '资治通鉴', '历史', '史记', '汉书', '三国志',
                    '帝王', '权力', '政治', '王朝', '兴衰',
                    '历史人物', '历史事件', '古代', '历代'
                ]
            },
            '🏢 组织与 HR': {
                'weight': 20,
                'keywords': [
                    '组织', '人力资源', 'HR', '招聘', '绩效', '薪酬',
                    '组织架构', '人才', '培养', '梯队', '企业文化'
                ]
            },
            '📱 产品与运营': {
                'weight': 15,
                'keywords': [
                    '产品', '运营', '用户增长', '数据分析', '转化',
                    '留存', '活跃', 'DAU', 'MAU', 'GMV', 'ROI',
                    '产品经理', '用户画像', '需求分析'
                ]
            },
            '📦 供应链': {
                'weight': 10,
                'keywords': [
                    '供应链', '物流', '仓储', '采购', '库存',
                    '供应商', '成本', '交付', '产业链'
                ]
            }
        }
        
        # 重分类日志
        self.reclassify_log = []
    
    def analyze_article(self, file_path: Path) -> dict:
        """深度分析文章内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"❌ 读取失败 {file_path.name}: {e}")
            return None
        
        # 提取元数据
        title = file_path.stem
        
        # 计算各主题得分
        topic_scores = {}
        text_lower = content.lower()
        title_lower = title.lower()
        
        for topic, config in self.topic_keywords.items():
            score = 0
            for keyword in config['keywords']:
                kw_lower = keyword.lower()
                # 标题匹配权重更高
                title_matches = title_lower.count(kw_lower)
                content_matches = text_lower.count(kw_lower)
                
                score += title_matches * 20  # 标题权重20
                score += content_matches * 5   # 内容权重5
            
            # 乘以主题权重系数
            score *= config['weight'] / 100
            
            if score > 0:
                topic_scores[topic] = score
        
        # 提取关键信息用于决策
        analysis = {
            'title': title,
            'file': file_path.name,
            'content_length': len(content),
            'topic_scores': topic_scores,
            'best_topic': None,
            'confidence': 0
        }
        
        if topic_scores:
            # 排序选择最佳主题
            sorted_topics = sorted(topic_scores.items(), key=lambda x: x[1], reverse=True)
            best_topic, best_score = sorted_topics[0]
            
            # 如果有第二高分，计算置信度
            if len(sorted_topics) > 1:
                second_score = sorted_topics[1][1]
                confidence = (best_score - second_score) / best_score if best_score > 0 else 0
            else:
                confidence = 1.0
            
            analysis['best_topic'] = best_topic
            analysis['confidence'] = confidence
            analysis['top_3'] = sorted_topics[:3]
        
        return analysis
    
    def get_target_topic(self, analysis: dict) -> str:
        """确定最终分类主题，确保无其他类别"""
        if not analysis or not analysis['best_topic']:
            # 保底策略：根据标题特征强制分配
            title = analysis['title'].lower() if analysis else ''
            
            # 根据标题关键词强制分配
            if any(kw in title for kw in ['思维', '思考', '认知', '心理']):
                return '🧠 认知与心理'
            elif any(kw in title for kw in ['系统', '框架', '体系']):
                return '🌐 系统思维'
            elif any(kw in title for kw in ['逻辑', '推理']):
                return '🎯 逻辑思维'
            elif any(kw in title for kw in ['职场', '工作', '管理']):
                return '💼 职场与管理'
            elif any(kw in title for kw in ['流程', '效率', 'sop']):
                return '⚙️ 流程管理'
            elif any(kw in title for kw in ['笔记', '知识', 'obsidian']):
                return '📝 Obsidian 与笔记'
            elif any(kw in title for kw in ['沟通', '表达', '说服']):
                return '💬 人性与沟通'
            elif any(kw in title for kw in ['创业', '商业', '赚钱']):
                return '🚀 创业与商业'
            elif any(kw in title for kw in ['汇报', 'ppt', '演讲']):
                return '📊 汇报与演示'
            elif any(kw in title for kw in ['ai', 'gpt', '大模型']):
                return '🤖 AI 与大模型'
            elif any(kw in title for kw in ['编程', '代码', 'github']):
                return '💻 编程开发'
            elif any(kw in title for kw in ['孙子兵法', '谋略']):
                return '📗 孙子兵法'
            elif any(kw in title for kw in ['毛选', '矛盾论', '战略']):
                return '📕 毛选与战略'
            else:
                # 最终保底：根据内容长度和标题语义
                # 分析标题中的核心名词
                if len(title) > 20:
                    # 长标题通常包含更具体的主题信息
                    if '读书' in title or '阅读' in title or '书' in title:
                        return '📝 Obsidian 与笔记'  # 与知识管理相关
                    elif '成长' in title or '人生' in title:
                        return '🧠 认知与心理'
                    elif '工作' in title or '职业' in title:
                        return '💼 职场与管理'
                
                # 如果实在无法确定，分配到最宽泛但有意义的类别
                # 学习与阅读的文章通常涉及：学习方法、知识获取、思维提升
                return '🧠 认知与心理'  # 最终兜底
        
        # 正常情况返回最佳匹配
        return analysis['best_topic']
    
    def reclassify_all(self, dry_run: bool = True) -> dict:
        """执行重分类"""
        if not self.source_dir.exists():
            print(f"❌ 源目录不存在: {self.source_dir}")
            return {}
        
        # 获取所有文章
        articles = list(self.source_dir.glob('*.md'))
        print(f"📁 发现 {len(articles)} 篇文章待重分类\n")
        
        # 分类统计
        topic_distribution = defaultdict(list)
        low_confidence = []
        
        # 分析每篇文章
        for i, article_path in enumerate(articles, 1):
            print(f"[{i}/{len(articles)}] 分析: {article_path.name[:50]}...")
            
            analysis = self.analyze_article(article_path)
            if not analysis:
                continue
            
            # 确定目标主题
            target_topic = self.get_target_topic(analysis)
            
            # 记录
            topic_distribution[target_topic].append({
                'file': article_path.name,
                'title': analysis['title'],
                'confidence': analysis.get('confidence', 0),
                'top_scores': analysis.get('top_3', [])
            })
            
            # 记录低置信度项目
            if analysis.get('confidence', 1) < 0.3:
                low_confidence.append({
                    'file': article_path.name,
                    'title': analysis['title'],
                    'assigned_topic': target_topic,
                    'confidence': analysis.get('confidence', 0)
                })
        
        # 输出预览
        print(f"\n{'='*60}")
        print("📊 重分类预览")
        print('='*60)
        
        for topic, items in sorted(topic_distribution.items(), key=lambda x: len(x[1]), reverse=True):
            print(f"\n{topic}: {len(items)} 篇")
            for item in items[:3]:  # 只显示前3篇
                conf_str = f"(置信度: {item['confidence']:.2f})" if item['confidence'] < 0.5 else ""
                print(f"  - {item['title'][:45]}... {conf_str}")
            if len(items) > 3:
                print(f"  ... 还有 {len(items)-3} 篇")
        
        # 低置信度警告
        if low_confidence:
            print(f"\n⚠️  低置信度分类 ({len(low_confidence)} 篇):")
            for item in low_confidence[:10]:
                print(f"  - {item['title'][:40]}... → {item['assigned_topic']} ({item['confidence']:.2f})")
        
        print(f"\n{'='*60}")
        print(f"总计: {len(articles)} 篇文章")
        print(f"分布在 {len(topic_distribution)} 个主题")
        print(f"✅ 无'其他'类别产生")
        print('='*60)
        
        if dry_run:
            print("\n🔍 当前为预览模式，未实际移动文件")
            print("   运行时使用 --execute 参数执行实际移动")
        
        return dict(topic_distribution)
    
    def execute_reclassification(self, topic_distribution: dict):
        """执行实际文件移动"""
        import shutil
        
        print(f"\n{'='*60}")
        print("🚀 开始执行重分类")
        print('='*60)
        
        moved_count = 0
        error_count = 0
        
        for topic, items in topic_distribution.items():
            # 创建目标目录
            target_dir = self.vault_path / "Cubox 导入/🤖 智能分类" / topic.replace('/', '_')
            target_dir.mkdir(parents=True, exist_ok=True)
            
            print(f"\n📁 {topic}: 移动 {len(items)} 篇文章")
            
            for item in items:
                source_file = self.source_dir / item['file']
                target_file = target_dir / item['file']
                
                try:
                    if source_file.exists():
                        # 如果目标已存在，添加序号
                        if target_file.exists():
                            base = target_file.stem
                            suffix = target_file.suffix
                            counter = 1
                            while target_file.exists():
                                target_file = target_dir / f"{base}_{counter}{suffix}"
                                counter += 1
                        
                        shutil.move(str(source_file), str(target_file))
                        moved_count += 1
                        print(f"  ✅ {item['file'][:50]}...")
                    else:
                        print(f"  ⚠️ 源文件不存在: {item['file']}")
                        error_count += 1
                        
                except Exception as e:
                    print(f"  ❌ 移动失败 {item['file']}: {e}")
                    error_count += 1
        
        # 更新索引文件
        self._update_topic_indices(topic_distribution)
        
        print(f"\n{'='*60}")
        print("✅ 重分类完成")
        print(f"   成功移动: {moved_count} 篇")
        print(f"   失败: {error_count} 篇")
        print('='*60)
    
    def _update_topic_indices(self, topic_distribution: dict):
        """更新各主题的索引文件"""
        from datetime import datetime
        
        for topic, items in topic_distribution.items():
            if not items:
                continue
                
            topic_dir = self.vault_path / "Cubox 导入/🤖 智能分类" / topic.replace('/', '_')
            index_file = topic_dir / f"{topic.replace(' ', '_')}_索引.md"
            
            # 生成索引内容
            index_content = f"""# {topic}

> 自动重分类时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}
> 来源: 📖 学习与阅读 (重分类)
> 文章数: {len(items)}

## 文章列表

"""
            for item in items:
                index_content += f"- [[{item['file'].replace('.md', '')}]]\n"
            
            # 追加到索引文件
            with open(index_file, 'a', encoding='utf-8') as f:
                f.write(index_content)
            
            print(f"  📝 更新索引: {topic}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='智能重分类"学习与阅读"文章')
    parser.add_argument('--execute', '-e', action='store_true', help='实际执行重分类（默认仅预览）')
    parser.add_argument('--target', '-t', default='📖 学习与阅读', help='要重分类的源主题')
    
    args = parser.parse_args()
    
    reclassifier = ArticleReclassifier()
    
    # 如果需要可以修改源目录
    if args.target != '📖 学习与阅读':
        reclassifier.source_dir = reclassifier.vault_path / f"Cubox 导入/🤖 智能分类/{args.target}"
    
    result = reclassifier.reclassify_all(dry_run=not args.execute)
    
    if args.execute and result:
        print("\n🚀 开始实际重分类...")
        reclassifier.execute_reclassification(result)


if __name__ == '__main__':
    main()
