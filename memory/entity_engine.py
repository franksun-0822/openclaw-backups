# Entity Extractor & Deduplication Engine
# 实体提取与去重检测引擎
# 版本: 1.0
# 特点: 轻量级、零外部依赖、异步执行

import re
import json
from pathlib import Path
from typing import List, Dict, Set, Tuple
from datetime import datetime

class LightweightEntityExtractor:
    """轻量级实体提取器 - 基于正则模式匹配"""
    
    def __init__(self):
        self.patterns = {
            'project': [
                r'(\w+项目)',
                r'(\w+方案)',
                r'(\w+计划)',
                r'(\w+分析)',
            ],
            'tech_stack': [
                r'(Python|LangChain|Ollama|Qwen|Docker|Git|Linux)',
                r'(OpenAI|Claude|GPT|Gemini|通义千问)',
                r'(Milvus|Chroma|Weaviate|向量数据库)',
                r'(RAG|LLM|Prompt|Embedding)',
            ],
            'decision': [
                r'(?:决定|选择|确定|采用)(?:了|用)?(\w+)',
                r'(?:使用|基于)(\w+)(?:而非|而不是)',
            ],
            'todo': [
                r'待(\w+)',
                r'需要(\w+)',
                r'下一步(\w+)',
                r'计划(\w+)',
            ],
            'person': [
                r'(孙总|洪亮|孙洪亮)',
                r'(招财)',
            ]
        }
    
    def extract(self, text: str) -> Dict[str, List[str]]:
        """提取文本中的实体"""
        entities = {category: [] for category in self.patterns}
        
        for category, patterns in self.patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                entities[category].extend(matches)
            
            # 去重
            entities[category] = list(set(entities[category]))
        
        return entities


class JaccardDeduplicator:
    """杰卡德距离去重检测器"""
    
    def __init__(self, threshold_exact: float = 0.85, threshold_similar: float = 0.60):
        self.threshold_exact = threshold_exact
        self.threshold_similar = threshold_similar
    
    def extract_keywords(self, text: str) -> Set[str]:
        """提取关键词（简单分词）"""
        # 保留中文字符、英文单词、数字
        import re
        words = re.findall(r'[\u4e00-\u9fa5]+|\w+', text.lower())
        return set(words)
    
    def jaccard_similarity(self, set1: Set[str], set2: Set[str]) -> float:
        """计算杰卡德相似度"""
        if not set1 or not set2:
            return 0.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def check_duplicate(self, new_text: str, existing_texts: List[str]) -> Tuple[str, float]:
        """
        检查是否重复
        返回: (action, similarity)
        action: 'SAVE_NEW', 'SKIP_DUPLICATE', 'MERGE'
        """
        new_keywords = self.extract_keywords(new_text)
        
        if not existing_texts:
            return 'SAVE_NEW', 0.0
        
        max_similarity = 0.0
        most_similar_idx = -1
        
        for idx, existing in enumerate(existing_texts):
            existing_keywords = self.extract_keywords(existing)
            similarity = self.jaccard_similarity(new_keywords, existing_keywords)
            
            if similarity > max_similarity:
                max_similarity = similarity
                most_similar_idx = idx
        
        if max_similarity >= self.threshold_exact:
            return 'SKIP_DUPLICATE', max_similarity
        elif max_similarity >= self.threshold_similar:
            return 'MERGE', max_similarity
        else:
            return 'SAVE_NEW', max_similarity


class MemoryOptimizer:
    """记忆优化器 - 整合实体提取和去重检测"""
    
    def __init__(self, workspace_path: str = "/Users/sunhongliang/.openclaw/workspace"):
        self.workspace = Path(workspace_path)
        self.extractor = LightweightEntityExtractor()
        self.deduplicator = JaccardDeduplicator()
        self.index_path = self.workspace / "memory" / "keyword-index.json"
        
    def process_memory(self, content: str, source_file: str) -> Dict:
        """处理新记忆 - 提取实体并检测重复"""
        result = {
            'timestamp': datetime.now().isoformat(),
            'source': source_file,
            'entities': {},
            'dedup_result': {},
            'action': 'PENDING'
        }
        
        # 1. 提取实体
        result['entities'] = self.extractor.extract(content)
        
        # 2. 去重检测（简化版，实际应查询历史记忆）
        # 这里仅演示，实际应读取最近的记忆进行对比
        result['dedup_result'] = {
            'similarity': 0.0,
            'action': 'SAVE_NEW'
        }
        
        return result
    
    def update_index(self, keywords: List[str], file_path: str):
        """更新关键词索引"""
        try:
            if self.index_path.exists():
                with open(self.index_path, 'r', encoding='utf-8') as f:
                    index = json.load(f)
            else:
                index = {'keywords': {}, 'stats': {}}
            
            for keyword in keywords:
                if keyword not in index['keywords']:
                    index['keywords'][keyword] = {
                        'files': [],
                        'priority': 'medium',
                        'last_updated': datetime.now().isoformat()
                    }
                
                if file_path not in index['keywords'][keyword]['files']:
                    index['keywords'][keyword]['files'].append(file_path)
                    index['keywords'][keyword]['last_updated'] = datetime.now().isoformat()
            
            # 更新统计
            index['stats']['total_keywords'] = len(index['keywords'])
            index['stats']['last_update'] = datetime.now().isoformat()
            
            with open(self.index_path, 'w', encoding='utf-8') as f:
                json.dump(index, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"Index update failed: {e}")


# 快捷函数接口
def extract_entities(text: str) -> Dict[str, List[str]]:
    """快捷函数：提取实体"""
    extractor = LightweightEntityExtractor()
    return extractor.extract(text)

def check_duplicate(new_text: str, existing_texts: List[str]) -> Tuple[str, float]:
    """快捷函数：检查重复"""
    deduplicator = JaccardDeduplicator()
    return deduplicator.check_duplicate(new_text, existing_texts)

# 使用示例
if __name__ == "__main__":
    # 测试实体提取
    test_text = """
    AI宠物项目已经启动，决定采用本地部署方案。
    使用Qwen大模型而非GPT-4，基于LangChain框架开发。
    待确认技术细节，下一步进行原型测试。
    """
    
    extractor = LightweightEntityExtractor()
    entities = extractor.extract(test_text)
    print("提取的实体:", json.dumps(entities, ensure_ascii=False, indent=2))
    
    # 测试去重检测
    new_memory = "AI宠物项目采用本地部署方案，使用Qwen模型"
    existing = [
        "AI宠物项目决定用本地部署",
        "完全不同的内容",
    ]
    
    deduplicator = JaccardDeduplicator()
    action, sim = deduplicator.check_duplicate(new_memory, existing)
    print(f"\n去重检测结果: {action}, 相似度: {sim:.2f}")
