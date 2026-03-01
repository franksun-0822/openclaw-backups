# RAG优化实施引擎
# 自动应用智能切分、Prompt模板化、两阶段检索

import yaml
import json
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime

class RAGOptimizationEngine:
    """RAG优化引擎 - 基于实战经验"""
    
    def __init__(self, workspace_path: str = "/Users/sunhongliang/.openclaw/workspace"):
        self.workspace = Path(workspace_path)
        self.config_dir = self.workspace / "memory" / "config"
        
        # 加载配置
        self.chunking_config = self._load_yaml("smart-chunking.yaml")
        self.prompt_config = self._load_yaml("prompt-templates.yaml")
        self.retrieval_config = self._load_yaml("two-stage-retrieval.yaml")
        
        print("✅ RAG优化引擎初始化完成")
        print(f"   - 语义切分配置: {len(self.chunking_config.get('strategies', {}))} 个策略")
        print(f"   - Prompt模板: {len(self.prompt_config.get('dynamic_templates', {}))} 个模板")
        print(f"   - 两阶段检索: 阶段1+阶段2")
    
    def _load_yaml(self, filename: str) -> dict:
        """加载YAML配置"""
        try:
            with open(self.config_dir / filename, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"⚠️ 配置加载失败 {filename}: {e}")
            return {}
    
    # ========== 优化1: 智能语义切分 ==========
    
    def smart_chunk(self, text: str, source_file: str, topic: str = "") -> List[Dict]:
        """
        智能语义切分
        - 按Markdown结构切分
        - 添加上下文路径
        - 保持语义完整
        """
        chunks = []
        
        # 获取切分策略
        strategies = self.chunking_config.get('strategies', {})
        markdown_config = strategies.get('markdown', {})
        
        if not markdown_config.get('enabled'):
            # 降级到简单切分
            return self._simple_chunk(text, source_file)
        
        # 解析Markdown结构
        lines = text.split('\n')
        current_headers = {1: "", 2: "", 3: ""}
        current_content = []
        max_size = markdown_config.get('rules', {}).get('max_chunk_size', 800)
        
        for line in lines:
            # 检测标题
            header_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            
            if header_match:
                # 保存之前的内容
                if current_content:
                    chunk_text = '\n'.join(current_content).strip()
                    if len(chunk_text) >= 100:  # min_chunk_size
                        chunk = self._create_chunk(
                            chunk_text, current_headers, source_file, topic
                        )
                        chunks.append(chunk)
                    current_content = []
                
                # 更新标题层级
                level = len(header_match.group(1))
                title = header_match.group(2)
                current_headers[level] = title
                # 清除下级标题
                for l in range(level + 1, 4):
                    current_headers[l] = ""
            
            current_content.append(line)
            
            # 检查是否超过最大大小
            content_so_far = '\n'.join(current_content)
            if len(content_so_far) > max_size:
                # 在段落边界切分
                chunk_text = content_so_far.strip()
                chunk = self._create_chunk(
                    chunk_text, current_headers, source_file, topic
                )
                chunks.append(chunk)
                current_content = []
        
        # 处理最后一段
        if current_content:
            chunk_text = '\n'.join(current_content).strip()
            if len(chunk_text) >= 100:
                chunk = self._create_chunk(
                    chunk_text, current_headers, source_file, topic
                )
                chunks.append(chunk)
        
        return chunks
    
    def _create_chunk(self, text: str, headers: Dict, source: str, topic: str) -> Dict:
        """创建chunk并添加元数据"""
        # 构建上下文路径
        path_parts = [h for h in [headers[1], headers[2], headers[3]] if h]
        context_path = " > ".join(path_parts) if path_parts else "未分类"
        
        return {
            "id": f"chunk_{hash(text) % 1000000}",
            "content": text,
            "context_path": context_path,
            "source_file": source,
            "timestamp": datetime.now().isoformat(),
            "topic": topic,
            "chunk_type": "markdown",
            "headers": dict(headers)
        }
    
    def _simple_chunk(self, text: str, source: str) -> List[Dict]:
        """降级方案：简单按段落切分"""
        paragraphs = text.split('\n\n')
        chunks = []
        for i, para in enumerate(paragraphs):
            if len(para.strip()) >= 50:
                chunks.append({
                    "id": f"chunk_simple_{i}",
                    "content": para.strip(),
                    "context_path": "未分类",
                    "source_file": source,
                    "timestamp": datetime.now().isoformat(),
                    "chunk_type": "simple"
                })
        return chunks
    
    # ========== 优化2: Prompt模板化 ==========
    
    def select_prompt_template(self, query: str) -> Tuple[str, str]:
        """
        根据查询选择Prompt模板
        返回: (template_type, prompt_text)
        """
        templates = self.prompt_config.get('dynamic_templates', {})
        core_instructions = self.prompt_config.get('core_instructions', '')
        
        # 检查各模板的触发条件
        query_lower = query.lower()
        
        # 优先级检查
        priority_order = [
            'memory_query',  # 最高优先级
            'code',
            'procedure', 
            'analysis',
            'general'        # 默认
        ]
        
        for template_name in priority_order:
            template = templates.get(template_name, {})
            if template_name == 'general':
                # 默认模板
                return template_name, self._build_prompt(template, core_instructions)
            
            triggers = template.get('triggers', {})
            keywords = triggers.get('keywords', [])
            
            # 检查关键词匹配
            if any(kw in query_lower for kw in keywords):
                return template_name, self._build_prompt(template, core_instructions)
        
        # 默认返回通用模板
        general = templates.get('general', {})
        return 'general', self._build_prompt(general, core_instructions)
    
    def _build_prompt(self, template: Dict, core_instructions: str) -> str:
        """构建完整Prompt"""
        template_text = template.get('template', '')
        # 替换变量
        prompt = template_text.replace('{core_instructions}', core_instructions)
        return prompt
    
    # ========== 优化3: 两阶段检索 ==========
    
    def two_stage_retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        两阶段检索
        阶段1: 关键词召回（粗筛）
        阶段2: 语义重排序（精排）
        """
        # 阶段1: 关键词检索
        candidates = self._keyword_retrieval(query, top_k=20)
        
        if not candidates:
            return []
        
        # 阶段2: 语义重排序
        ranked = self._semantic_rerank(query, candidates, top_k=top_k)
        
        return ranked
    
    def _keyword_retrieval(self, query: str, top_k: int = 20) -> List[Dict]:
        """阶段1: 关键词检索"""
        # 简化实现：从关键词索引查找
        try:
            index_path = self.workspace / "memory" / "keyword-index.json"
            with open(index_path, 'r', encoding='utf-8') as f:
                index = json.load(f)
            
            # 提取查询关键词
            query_keywords = self._extract_keywords(query)
            
            # 查找匹配的文件
            candidates = {}
            for keyword in query_keywords:
                if keyword in index.get('keywords', {}):
                    for file_path in index['keywords'][keyword].get('files', []):
                        if file_path not in candidates:
                            candidates[file_path] = {'score': 1, 'matches': [keyword]}
                        else:
                            candidates[file_path]['score'] += 1
                            candidates[file_path]['matches'].append(keyword)
            
            # 按分数排序
            sorted_candidates = sorted(
                candidates.items(), 
                key=lambda x: x[1]['score'], 
                reverse=True
            )[:top_k]
            
            return [{'file': f, 'score': s['score'], 'matches': s['matches']} 
                    for f, s in sorted_candidates]
            
        except Exception as e:
            print(f"⚠️ 关键词检索失败: {e}")
            return []
    
    def _semantic_rerank(self, query: str, candidates: List[Dict], top_k: int = 5) -> List[Dict]:
        """阶段2: 语义重排序（使用杰卡德相似度）"""
        query_keywords = set(self._extract_keywords(query))
        
        reranked = []
        for cand in candidates:
            # 读取文件内容
            file_path = self.workspace / cand['file']
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 提取文件关键词
                file_keywords = set(self._extract_keywords(content))
                
                # 计算杰卡德相似度
                intersection = len(query_keywords & file_keywords)
                union = len(query_keywords | file_keywords)
                jaccard = intersection / union if union > 0 else 0
                
                # 综合评分
                keyword_score = cand['score'] / 10  # 归一化
                final_score = jaccard * 0.6 + keyword_score * 0.4
                
                reranked.append({
                    **cand,
                    'jaccard_score': jaccard,
                    'final_score': final_score
                })
            except:
                continue
        
        # 按最终分数排序
        reranked.sort(key=lambda x: x['final_score'], reverse=True)
        return reranked[:top_k]
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词（简化版）"""
        # 保留中文字符、英文单词、数字
        import re
        words = re.findall(r'[\u4e00-\u9fa5]+|\w+', text.lower())
        # 过滤停用词（简化）
        stopwords = {'的', '了', '是', '我', '你', '在', '和', '就', '不', '人', '有', '都', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
        return [w for w in words if len(w) > 1 and w not in stopwords]
    
    def get_stats(self) -> Dict:
        """获取优化统计"""
        return {
            'chunking_strategies': len(self.chunking_config.get('strategies', {})),
            'prompt_templates': len(self.prompt_config.get('dynamic_templates', {})),
            'retrieval_stages': 2,
            'status': 'active'
        }

# 快捷函数接口
def smart_chunk(text: str, source: str, topic: str = "") -> List[Dict]:
    """智能语义切分"""
    engine = RAGOptimizationEngine()
    return engine.smart_chunk(text, source, topic)

def select_template(query: str) -> Tuple[str, str]:
    """选择Prompt模板"""
    engine = RAGOptimizationEngine()
    return engine.select_prompt_template(query)

def retrieve(query: str, top_k: int = 5) -> List[Dict]:
    """两阶段检索"""
    engine = RAGOptimizationEngine()
    return engine.two_stage_retrieve(query, top_k)

# 使用示例
if __name__ == "__main__":
    engine = RAGOptimizationEngine()
    print("\n=== RAG优化引擎统计 ===")
    print(engine.get_stats())
    
    # 测试智能切分
    test_text = """
    # AI宠物项目
    
    ## 技术选型
    决定采用本地部署方案，使用Qwen模型而非GPT-4。
    
    ## 开发框架
    基于LangChain框架开发，集成向量数据库。
    """
    chunks = engine.smart_chunk(test_text, "test.md", "AI宠物")
    print(f"\n=== 智能切分测试 ===")
    print(f"切分出 {len(chunks)} 个chunk")
    for c in chunks:
        print(f"  - {c['context_path']}: {c['content'][:50]}...")
    
    # 测试模板选择
    queries = ["分析一下AI宠物市场", "怎么实现本地部署", "之前的项目怎么样了"]
    print(f"\n=== Prompt模板选择测试 ===")
    for q in queries:
        template_type, _ = engine.select_prompt_template(q)
        print(f"  '{q}' -> {template_type}")
