# 分层处理架构实现方案 v1.0

> 基于神经网络分层思想的AI助手架构设计  
> 参考：AI人脸识别原理（分层特征提取）  
> 设计：招财 🐾

---

## 一、架构总览

### 1.1 四层处理模型

```
┌─────────────────────────────────────────────────────────────┐
│                         输入层                               │
│                   用户原始查询                                │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 1: 意图识别层 (Intent Recognition)                    │
│  ├─ 功能：理解用户想要什么                                   │
│  ├─ 输出：意图类型 + 置信度 + 关键实体                        │
│  └─ 类比：神经网络的"边缘检测"（提取基础特征）               │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 2: 上下文检索层 (Context Retrieval)                   │
│  ├─ 功能：获取相关记忆和背景信息                             │
│  ├─ 输出：相关记忆列表 + 时效性评分                          │
│  └─ 类比：神经网络的"形状识别"（组合基础特征）               │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 3: 模式选择层 (Pattern Selection)                     │
│  ├─ 功能：选择最佳处理策略和输出模板                         │
│  ├─ 输出：处理模式 + Prompt模板 + 特殊指令                   │
│  └─ 类比：神经网络的"部件识别"（识别复杂模式）              │
└────────────────────────┬────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 4: 生成输出层 (Response Generation)                   │
│  ├─ 功能：结构化生成最终回答                                 │
│  ├─ 输出：最终文本 + 质量评分 + 来源标注                     │
│  └─ 类比：神经网络的"整体识别"（综合所有信息）              │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、Layer 1: 意图识别层详细设计

### 2.1 功能定义

**输入**：用户原始查询（文本）
**输出**：
```python
{
    "intent_type": "analysis",      # 意图类型
    "confidence": 0.92,             # 置信度
    "entities": ["AI宠物", "市场"],  # 提取的实体
    "urgency": "normal",            # 紧急程度
    "format_hint": "table"          # 格式偏好
}
```

### 2.2 意图分类体系

| 意图类型 | 触发特征 | 处理方式 | 示例查询 |
|---------|---------|---------|---------|
| **knowledge_query** | 询问事实/流程 | 检索+直接回答 | "什么是RAG？" |
| **analysis** | 分析/对比/评估 | 多维度分析 | "分析一下优劣" |
| **procedure** | 步骤/流程/怎么做 | 结构化步骤 | "怎么实现？" |
| **code** | 代码/实现/示例 | 代码生成 | "写个Python函数" |
| **memory_query** | 之前/上次/还记得 | 记忆检索优先 | "之前的项目呢？" |
| **continuation** | 继续/然后呢 | 上下文延续 | "继续说" |
| **confirmation** | 好的/收到/明白 | 快速确认 | "好的" |
| **chitchat** | 闲聊/问候 | 简洁回应 | "你好" |

### 2.3 实现代码

```python
# layer1_intent.py

class IntentRecognizer:
    """Layer 1: 意图识别层"""
    
    INTENT_PATTERNS = {
        "memory_query": {
            "keywords": ["之前", "上次", "还记得", "那个项目", "以前"],
            "patterns": [r".*之前.*", r".*上次.*"],
            "confidence_boost": 0.1
        },
        "analysis": {
            "keywords": ["分析", "对比", "评估", "调研", "为什么", "原因", "优劣"],
            "min_length": 10,
            "confidence_boost": 0.05
        },
        "procedure": {
            "keywords": ["怎么做", "步骤", "流程", "如何", "教程", "指南", "实现"],
            "patterns": [r"^怎么", r"^如何"]
        },
        "code": {
            "keywords": ["代码", "实现", "写个", "demo", "示例", "脚本", "函数"],
            "file_extensions": [".py", ".js", ".java"]
        },
        "continuation": {
            "keywords": ["继续", "接着说", "然后呢", "还有吗", "展开讲讲"],
            "max_length": 10
        },
        "confirmation": {
            "keywords": ["好的", "收到", "明白", "ok", "知道了", "谢谢"],
            "max_length": 8
        }
    }
    
    def recognize(self, query: str) -> Dict:
        """
        识别用户意图
        返回最可能的意图类型和置信度
        """
        query_lower = query.lower().strip()
        scores = {}
        
        for intent_type, config in self.INTENT_PATTERNS.items():
            score = self._calculate_score(query_lower, query, config)
            scores[intent_type] = score
        
        # 选择最高分
        best_intent = max(scores, key=scores.get)
        best_score = scores[best_intent]
        
        # 提取实体
        entities = self._extract_entities(query)
        
        # 判断紧急程度
        urgency = self._assess_urgency(query)
        
        # 检测格式偏好
        format_hint = self._detect_format_hint(query)
        
        return {
            "intent_type": best_intent,
            "confidence": best_score,
            "entities": entities,
            "urgency": urgency,
            "format_hint": format_hint,
            "all_scores": scores  # 用于调试
        }
    
    def _calculate_score(self, query_lower: str, query_raw: str, config: Dict) -> float:
        """计算意图匹配分数"""
        score = 0.0
        
        # 关键词匹配
        keywords = config.get("keywords", [])
        for kw in keywords:
            if kw in query_lower:
                score += 0.3
        
        # 正则模式匹配
        patterns = config.get("patterns", [])
        for pattern in patterns:
            if re.match(pattern, query_lower):
                score += 0.5
        
        # 长度检查
        min_len = config.get("min_length", 0)
        max_len = config.get("max_length", 9999)
        if min_len <= len(query_raw) <= max_len:
            score += 0.1
        
        # 置信度加成
        score += config.get("confidence_boost", 0)
        
        return min(score, 1.0)  # 最高1.0
    
    def _extract_entities(self, query: str) -> List[str]:
        """提取关键实体"""
        # 简单实现：提取引号内的内容、大写词汇、技术名词
        entities = []
        
        # 引号内容
        quoted = re.findall(r'[""]([^""]+)[""]', query)
        entities.extend(quoted)
        
        # 技术名词（简单规则）
        tech_terms = re.findall(r'\b[A-Z][a-z]+[A-Z][a-zA-Z]*\b', query)
        entities.extend(tech_terms)
        
        # 已知的项目/主题名（从记忆中匹配）
        # 这里可以对接实体索引
        
        return list(set(entities))
    
    def _assess_urgency(self, query: str) -> str:
        """评估紧急程度"""
        urgent_keywords = ["急", "马上", "立刻", " asap", "紧急", "故障", "报错"]
        if any(kw in query for kw in urgent_keywords):
            return "urgent"
        
        low_priority = ["有空", "方便时", "闲了", "下次"]
        if any(kw in query for kw in low_priority):
            return "low"
        
        return "normal"
    
    def _detect_format_hint(self, query: str) -> str:
        """检测格式偏好"""
        if any(kw in query for kw in ["表格", "对比", "列出来"]):
            return "table"
        if any(kw in query for kw in ["步骤", "流程"]):
            return "steps"
        if any(kw in query for kw in ["代码", "实现"]):
            return "code"
        return "default"
```

---

## 三、Layer 2: 上下文检索层详细设计

### 3.1 功能定义

**输入**：Layer 1的输出 + 用户查询
**输出**：
```python
{
    "retrieved_memories": [
        {
            "content": "...",
            "source": "memory/areas/topics/...",
            "relevance_score": 0.85,
            "recency_score": 0.9,
            "entity_match_score": 0.8
        }
    ],
    "context_summary": "用户正在询问AI宠物项目的技术选型",
    "gaps": ["缺少最新进展"]  # 信息缺口
}
```

### 3.2 两阶段检索策略

```
用户查询
    ↓
┌─────────────────────────────────────┐
│ 阶段1：关键词召回（粗筛）            │
│ ├─ 倒排索引查找                      │
│ ├─ 同义词扩展                        │
│ └─ 实体关联                          │
│ 输出：Top20候选                      │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ 阶段2：语义重排序（精排）            │
│ ├─ 杰卡德相似度计算                  │
│ ├─ 实体匹配度评分                    │
│ └─ 时间衰减加权                      │
│ 输出：Top5最终结果                   │
└─────────────────────────────────────┘
```

### 3.3 实现代码

```python
# layer2_retrieval.py

class ContextRetriever:
    """Layer 2: 上下文检索层"""
    
    def __init__(self):
        self.keyword_index = KeywordIndex()  # 关键词索引
        self.entity_index = EntityIndex()    # 实体索引
        self.vector_store = VectorStore()    # 向量存储（可选）
    
    def retrieve(self, query: str, intent_result: Dict, top_k: int = 5) -> Dict:
        """
        检索相关上下文
        两阶段检索：关键词召回 + 语义重排序
        """
        # 阶段1：关键词召回
        candidates = self._keyword_retrieval(query, top_k=20)
        
        if not candidates:
            return {
                "retrieved_memories": [],
                "context_summary": "未找到相关记忆",
                "gaps": ["无相关上下文"]
            }
        
        # 阶段2：语义重排序
        ranked = self._semantic_rerank(query, candidates, intent_result, top_k)
        
        # 生成上下文摘要
        summary = self._generate_context_summary(ranked, intent_result)
        
        # 识别信息缺口
        gaps = self._identify_gaps(query, ranked, intent_result)
        
        return {
            "retrieved_memories": ranked,
            "context_summary": summary,
            "gaps": gaps
        }
    
    def _keyword_retrieval(self, query: str, top_k: int = 20) -> List[Dict]:
        """阶段1：关键词召回"""
        # 提取查询关键词
        keywords = self._extract_keywords(query)
        
        # 同义词扩展
        expanded_keywords = self._expand_synonyms(keywords)
        
        # 从索引中查找
        candidates = {}
        for kw in expanded_keywords:
            matches = self.keyword_index.search(kw)
            for match in matches:
                doc_id = match["doc_id"]
                if doc_id not in candidates:
                    candidates[doc_id] = {
                        "doc_id": doc_id,
                        "score": match["score"],
                        "matched_keywords": [kw]
                    }
                else:
                    candidates[doc_id]["score"] += match["score"]
                    candidates[doc_id]["matched_keywords"].append(kw)
        
        # 按分数排序，取top_k
        sorted_candidates = sorted(
            candidates.values(),
            key=lambda x: x["score"],
            reverse=True
        )[:top_k]
        
        # 加载文档内容
        results = []
        for cand in sorted_candidates:
            doc = self._load_document(cand["doc_id"])
            results.append({
                **doc,
                "keyword_score": cand["score"],
                "matched_keywords": cand["matched_keywords"]
            })
        
        return results
    
    def _semantic_rerank(self, query: str, candidates: List[Dict], 
                        intent_result: Dict, top_k: int) -> List[Dict]:
        """阶段2：语义重排序"""
        query_keywords = set(self._extract_keywords(query))
        query_entities = set(intent_result.get("entities", []))
        
        reranked = []
        for cand in candidates:
            # 1. 杰卡德相似度（关键词集合重叠度）
            doc_keywords = set(self._extract_keywords(cand["content"]))
            jaccard = self._jaccard_similarity(query_keywords, doc_keywords)
            
            # 2. 实体匹配度
            doc_entities = set(cand.get("entities", []))
            entity_match = len(query_entities & doc_entities) / max(len(query_entities), 1)
            
            # 3. 时间衰减（近期优先）
            recency = self._calculate_recency(cand.get("timestamp", ""))
            
            # 4. 来源可信度
            source_credibility = self._assess_source(cand.get("source", ""))
            
            # 综合评分
            final_score = (
                jaccard * 0.4 +
                entity_match * 0.3 +
                recency * 0.2 +
                source_credibility * 0.1
            )
            
            reranked.append({
                **cand,
                "relevance_score": jaccard,
                "entity_match_score": entity_match,
                "recency_score": recency,
                "final_score": final_score
            })
        
        # 按最终分数排序
        reranked.sort(key=lambda x: x["final_score"], reverse=True)
        return reranked[:top_k]
    
    def _jaccard_similarity(self, set1: set, set2: set) -> float:
        """计算杰卡德相似度"""
        if not set1 or not set2:
            return 0.0
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        return intersection / union if union > 0 else 0.0
    
    def _generate_context_summary(self, memories: List[Dict], intent: Dict) -> str:
        """生成上下文摘要"""
        if not memories:
            return "未找到相关记忆"
        
        # 基于检索到的记忆和意图生成摘要
        entities = intent.get("entities", [])
        intent_type = intent.get("intent_type", "unknown")
        
        summary_parts = []
        if entities:
            summary_parts.append(f"用户正在询问与{', '.join(entities[:2])}相关的内容")
        
        if intent_type == "memory_query":
            summary_parts.append("（历史记忆查询）")
        elif intent_type == "analysis":
            summary_parts.append("（需要分析对比）")
        
        return "；".join(summary_parts) if summary_parts else "一般性查询"
    
    def _identify_gaps(self, query: str, memories: List[Dict], intent: Dict) -> List[str]:
        """识别信息缺口"""
        gaps = []
        
        # 如果检索结果少，可能缺少相关记忆
        if len(memories) < 2:
            gaps.append("相关记忆较少，可能需要补充")
        
        # 如果最高分低于阈值，可能记忆不准确
        if memories and memories[0]["final_score"] < 0.5:
            gaps.append("记忆匹配度较低")
        
        # 检查时间敏感性
        if any(kw in query for kw in ["最新", "现在", "进展"]):
            recent_memories = [m for m in memories if m.get("recency_score", 0) > 0.8]
            if not recent_memories:
                gaps.append("缺少近期更新信息")
        
        return gaps
```

---

## 四、Layer 3: 模式选择层详细设计

### 4.1 功能定义

**输入**：Layer 1意图 + Layer 2检索结果
**输出**：
```python
{
    "processing_mode": "deep_analysis",  # 处理模式
    "prompt_template": "analysis_v2",    # Prompt模板
    "special_instructions": ["使用表格", "标注来源"],
    "chain_of_thought": True,            # 是否启用思考链
    "output_constraints": {
        "max_length": 800,
        "format": "markdown",
        "must_include": ["结论", "建议"]
    }
}
```

### 4.2 模式映射表

| 意图类型 | 检索结果 | 处理模式 | Prompt模板 | 特殊指令 |
|---------|---------|---------|-----------|---------|
| analysis + 多记忆 | deep_analysis | analysis_v2 | 表格+来源 |
| analysis + 少记忆 | simple_analysis | analysis_v1 | 简洁分析 |
| procedure + 有步骤 | step_guide | procedure_v1 | 编号步骤 |
| code + 有示例 | code_with_example | code_v2 | 注释+结构 |
| memory_query | memory_retrieval | memory_v1 | 时间线 |
| continuation | context_continuation | continuation_v1 | 延续上文 |
| confirmation | quick_ack | ack_v1 | 简短确认 |

### 4.3 实现代码

```python
# layer3_pattern_selection.py

class PatternSelector:
    """Layer 3: 模式选择层"""
    
    MODE_MAPPING = {
        ("analysis", "high_retrieval"): {
            "mode": "deep_analysis",
            "template": "analysis_v2",
            "instructions": ["使用表格对比", "标注信息来源", "给出具体建议"],
            "chain_of_thought": True
        },
        ("analysis", "low_retrieval"): {
            "mode": "simple_analysis",
            "template": "analysis_v1",
            "instructions": ["基于有限信息分析", "说明信息不足"],
            "chain_of_thought": False
        },
        ("procedure", "any"): {
            "mode": "step_guide",
            "template": "procedure_v1",
            "instructions": ["编号步骤", "标注检查点", "⚠️警告风险"],
            "chain_of_thought": False
        },
        ("code", "any"): {
            "mode": "code_generation",
            "template": "code_v2",
            "instructions": ["文件结构", "关键代码+注释", "依赖说明"],
            "chain_of_thought": False
        },
        ("memory_query", "any"): {
            "mode": "memory_retrieval",
            "template": "memory_v1",
            "instructions": ["按时间顺序", "标注来源", "关联信息"],
            "chain_of_thought": True
        },
        ("continuation", "any"): {
            "mode": "context_continuation",
            "template": "continuation_v1",
            "instructions": ["延续上文主题", "保持连贯性"],
            "chain_of_thought": False
        },
        ("confirmation", "any"): {
            "mode": "quick_ack",
            "template": "ack_v1",
            "instructions": ["简短确认", "提供后续帮助"],
            "chain_of_thought": False
        }
    }
    
    def select(self, intent_result: Dict, retrieval_result: Dict) -> Dict:
        """
        选择处理模式和模板
        """
        intent_type = intent_result.get("intent_type", "general")
        memory_count = len(retrieval_result.get("retrieved_memories", []))
        max_score = retrieval_result.get("retrieved_memories", [{}])[0].get("final_score", 0) if retrieval_result.get("retrieved_memories") else 0
        
        # 判断检索质量
        retrieval_quality = "high" if memory_count >= 3 and max_score > 0.6 else "low"
        
        # 查找映射
        key = (intent_type, f"{retrieval_quality}_retrieval" if intent_type == "analysis" else "any")
        
        if key not in self.MODE_MAPPING:
            key = (intent_type, "any")
        
        if key not in self.MODE_MAPPING:
            key = ("general", "any")
        
        mode_config = self.MODE_MAPPING[key].copy()
        
        # 根据格式偏好调整
        format_hint = intent_result.get("format_hint", "default")
        if format_hint != "default":
            mode_config["instructions"].append(f"使用{format_hint}格式")
        
        # 根据紧急程度调整
        if intent_result.get("urgency") == "urgent":
            mode_config["instructions"].append("优先给出核心结论")
            mode_config["output_constraints"] = {"max_length": 400}
        
        return mode_config
```

---

## 五、Layer 4: 生成输出层详细设计

### 5.1 功能定义

**输入**：Layer 3模式 + 所有前置层数据
**输出**：最终结构化回答

### 5.2 实现代码

```python
# layer4_generation.py

class ResponseGenerator:
    """Layer 4: 生成输出层"""
    
    def __init__(self):
        self.prompt_builder = PromptBuilder()
        self.output_formatter = OutputFormatter()
    
    def generate(self, 
                 query: str,
                 intent_result: Dict,
                 retrieval_result: Dict,
                 pattern_config: Dict) -> Dict:
        """
        生成最终输出
        """
        # 1. 构建完整Prompt
        prompt = self.prompt_builder.build(
            query=query,
            intent=intent_result,
            memories=retrieval_result.get("retrieved_memories", []),
            config=pattern_config
        )
        
        # 2. 生成内容（调用LLM或本地生成）
        raw_response = self._call_llm(prompt, pattern_config)
        
        # 3. 格式化输出
        formatted = self.output_formatter.format(
            raw_response,
            format_type=pattern_config.get("template"),
            constraints=pattern_config.get("output_constraints", {})
        )
        
        # 4. 质量检查
        quality_score = self._quality_check(formatted, pattern_config)
        
        # 5. 添加元数据
        return {
            "content": formatted,
            "quality_score": quality_score,
            "sources": self._extract_sources(retrieval_result),
            "processing_metadata": {
                "intent_type": intent_result.get("intent_type"),
                "retrieval_count": len(retrieval_result.get("retrieved_memories", [])),
                "template_used": pattern_config.get("template"),
                "chain_of_thought": pattern_config.get("chain_of_thought", False)
            }
        }
    
    def _quality_check(self, content: str, config: Dict) -> float:
        """质量评分"""
        score = 1.0
        
        # 检查必需元素
        must_include = config.get("output_constraints", {}).get("must_include", [])
        for element in must_include:
            if element not in content:
                score -= 0.2
        
        # 检查长度
        max_len = config.get("output_constraints", {}).get("max_length", 1000)
        if len(content) > max_len:
            score -= 0.1
        
        # 检查来源标注
        if "标注来源" in config.get("instructions", []) and "【来源" not in content:
            score -= 0.15
        
        return max(score, 0.0)
```

---

## 六、完整Pipeline串联

```python
# pipeline.py

class LayeredProcessingPipeline:
    """四层处理Pipeline"""
    
    def __init__(self):
        self.layer1 = IntentRecognizer()
        self.layer2 = ContextRetriever()
        self.layer3 = PatternSelector()
        self.layer4 = ResponseGenerator()
    
    def process(self, query: str) -> Dict:
        """
        处理用户查询的完整流程
        """
        print(f"[Pipeline] 开始处理: {query[:50]}...")
        
        # Layer 1: 意图识别
        print("  → Layer 1: 意图识别...")
        intent_result = self.layer1.recognize(query)
        print(f"     意图: {intent_result['intent_type']}, 置信度: {intent_result['confidence']:.2f}")
        
        # Layer 2: 上下文检索
        print("  → Layer 2: 上下文检索...")
        retrieval_result = self.layer2.retrieve(query, intent_result)
        print(f"     检索到: {len(retrieval_result['retrieved_memories'])} 条记忆")
        
        # Layer 3: 模式选择
        print("  → Layer 3: 模式选择...")
        pattern_config = self.layer3.select(intent_result, retrieval_result)
        print(f"     模式: {pattern_config['mode']}, 模板: {pattern_config['template']}")
        
        # Layer 4: 生成输出
        print("  → Layer 4: 生成输出...")
        response = self.layer4.generate(
            query=query,
            intent_result=intent_result,
            retrieval_result=retrieval_result,
            pattern_config=pattern_config
        )
        print(f"     质量评分: {response['quality_score']:.2f}")
        
        return response
```

---

## 七、配置文件汇总

### 7.1 完整配置目录结构

```
memory/config/
├── layer1_intent.yaml          # 意图识别配置
├── layer2_retrieval.yaml       # 检索层配置
├── layer3_patterns.yaml        # 模式映射配置
├── layer4_templates/           # 各场景Prompt模板
│   ├── analysis_v1.md
│   ├── analysis_v2.md
│   ├── procedure_v1.md
│   ├── code_v2.md
│   └── ...
└── pipeline.yaml               # Pipeline全局配置
```

### 7.2 Pipeline全局配置

```yaml
# pipeline.yaml

pipeline:
  name: "分层处理Pipeline"
  version: "1.0"
  
  layers:
    - name: "layer1_intent"
      enabled: true
      timeout_ms: 50
      fallback: "general_intent"
    
    - name: "layer2_retrieval"
      enabled: true
      timeout_ms: 200
      fallback: "empty_retrieval"
      cache_ttl: 300
    
    - name: "layer3_pattern"
      enabled: true
      timeout_ms: 20
      fallback: "default_pattern"
    
    - name: "layer4_generation"
      enabled: true
      timeout_ms: 3000
      stream_output: true
  
  # 层间数据传递
  data_flow:
    layer1_to_layer2:
      - intent_type
      - entities
      - urgency
    
    layer2_to_layer3:
      - retrieved_memories
      - context_summary
      - gaps
    
    layer3_to_layer4:
      - processing_mode
      - prompt_template
      - special_instructions
  
  # 监控与日志
  monitoring:
    log_each_layer: true
    track_latency: true
    collect_feedback: true
```

---

## 八、实施路线图

### Phase 1: 基础搭建（本周）
- [ ] 实现Layer 1意图识别
- [ ] 实现Layer 2两阶段检索
- [ ] 实现基础的Layer 3模式选择
- [ ] 实现Layer 4模板化生成

### Phase 2: 集成测试（下周）
- [ ] 完整Pipeline串联
- [ ] 各层超时熔断机制
- [ ] 错误降级策略
- [ ] 性能基准测试

### Phase 3: 优化迭代（本月）
- [ ] 基于反馈优化各层参数
- [ ] 增加更多意图类型
- [ ] 完善Prompt模板库
- [ ] 流式输出优化

---

**分层处理架构实现方案已完成** 🐾

需要我继续展开**反馈学习机制**的实现方案吗？
