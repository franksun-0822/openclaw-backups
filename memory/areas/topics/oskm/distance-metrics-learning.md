# 机器学习距离度量方法 - 深度学习笔记

> 原文：https://www.cnblogs.com/fuminer/p/18820241  
> 分析：招财 🐾  
> 维度：技术知识 + 自我优化应用

---

## 第一部分：核心距离度量方法

### 方法速查表

| 距离方法 | 公式 | 核心特点 | 时间复杂度 | 主要用途 |
|---------|------|----------|-----------|----------|
| **欧氏距离** | $\sqrt{\sum(x_i-y_i)^2}$ | 直线距离，几何直观 | O(n) | 空间距离、KNN、K-Means |
| **曼哈顿距离** | $\sum\|x_i-y_i\|$ | 坐标轴距离之和 | O(n) | 路径规划、高维数据 |
| **余弦距离** | $1 - \frac{x·y}{\|x\|\|y\|}$ | 关注方向，忽略大小 | O(n) | 文本相似度、推荐系统 |
| **杰卡德距离** | $1 - \frac{\|x∩y\|}{\|x∪y\|}$ | 集合差异，交并比 | O(n) | 标签匹配、去重、文本分析 |
| **汉明距离** | $\sum δ(x_i≠y_i)$ | 不同位置计数 | O(n) | 错误检测、基因序列、差异比对 |

### 1. 欧氏距离 (Euclidean Distance)

**直觉**：两点之间的直线距离（勾股定理）

**公式**：
$$D(x,y) = \sqrt{\sum_{i=1}^n(x_i-y_i)^2}$$

**适用场景**：
- 低维空间（2D/3D）
- 特征尺度一致
- K-Means聚类
- KNN分类

**Python实现**：
```python
import numpy as np
from scipy.spatial import distance

# NumPy实现
def euclidean_distance(x, y):
    return np.sqrt(np.sum((np.array(x) - np.array(y))**2))

# SciPy实现
distance.euclidean(x, y)
```

**优缺点**：
- ✅ 几何直观、数学性质良好（满足三角不等式）
- ❌ 对异常值敏感、高维空间退化（维度灾难）

---

### 2. 曼哈顿距离 (Manhattan Distance)

**直觉**：城市街区行走距离（只能沿坐标轴移动）

**公式**：
$$D(x,y) = \sum_{i=1}^n|x_i-y_i|$$

**适用场景**：
- 网格路径规划（城市交通、机器人）
- 高维数据（比欧氏距离更鲁棒）
- 特征尺度差异大的数据

**Python实现**：
```python
from scipy.spatial import distance

# NumPy实现
np.sum(np.abs(np.array(x) - np.array(y)))

# SciPy实现
distance.cityblock(x, y)
```

**vs 欧氏距离**：
| 场景 | 推荐 | 原因 |
|------|------|------|
| 物理空间距离 | 欧氏 | 符合直觉 |
| 网格路径 | 曼哈顿 | 符合实际路径 |
| 高维数据 | 曼哈顿 | 对异常值更鲁棒 |

---

### 3. 余弦距离 (Cosine Distance)

**直觉**：两个向量夹角的余弦值，关注方向而非大小

**公式**：
$$D(x,y) = 1 - \cos(θ) = 1 - \frac{x · y}{\|x\| \|y\|}$$

**关键特性**：
- 取值范围：[0, 2]（距离），余弦相似度：[-1, 1]
- 0° → 距离=0（完全相同方向）
- 90° → 距离=1（正交，无关）
- 180° → 距离=2（完全相反）

**适用场景**：
- 文本相似度（TF-IDF向量）
- 推荐系统（用户兴趣匹配）
- 高维稀疏数据
- **RAG中的语义检索**

**Python实现**：
```python
from scipy.spatial import distance

# 余弦距离 = 1 - 余弦相似度
distance.cosine(x, y)  # 输出范围[0, 2]

# 余弦相似度
from sklearn.metrics.pairwise import cosine_similarity
cosine_similarity([x], [y])  # 输出范围[-1, 1]
```

**为什么适合文本？**
```
文档A："机器学习是人工智能的一个分支"（100字）
文档B："机器学习是人工智能的一个分支"（1000字，复制10遍）

欧氏距离：很大（长度不同）
余弦距离：0（方向完全相同）

→ 余弦距离捕捉"主题相似性"而非"长度相似性"
```

---

### 4. 杰卡德距离 (Jaccard Distance)

**直觉**：集合差异程度，交集 vs 并集

**公式**：
$$D(x,y) = 1 - \frac{|x ∩ y|}{|x ∪ y|}$$

**取值范围**：[0, 1]
- 0：完全相同
- 1：完全不同

**适用场景**：
- 集合相似度（标签、关键词）
- 数据去重
- 图像IoU（交并比）
- 二进制特征

**Python实现**：
```python
def jaccard_distance(x, y):
    intersection = set(x).intersection(set(y))
    union = set(x).union(set(y))
    return 1 - len(intersection) / len(union)

# SciPy（仅支持二进制）
distance.jaccard(x, y)
```

**vs 余弦距离**：
| 特征 | 杰卡德 | 余弦 |
|------|--------|------|
| 输入 | 集合/二进制 | 实数向量 |
| 关注 | 共有元素比例 | 方向一致性 |
| 适合 | 标签、关键词 | TF-IDF、稠密向量 |

---

### 5. 汉明距离 (Hamming Distance)

**直觉**：等长字符串中不同字符的位置数

**公式**：
$$D(x,y) = \sum_{i=1}^n δ(x_i ≠ y_i)$$

**适用场景**：
- 错误检测与纠正（编码理论）
- 基因序列比对
- 版本差异检测
- 数据完整性校验

**Python实现**：
```python
def hamming_distance(x, y):
    if len(x) != len(y):
        raise ValueError("长度必须相等")
    return sum(xi != yi for xi, yi in zip(x, y))

# SciPy
distance.hamming(list(x), list(y))
```

---

## 第二部分：方法选择决策树

```
数据类型是什么？
    │
    ├─► 实数向量 ──► 关注大小？
    │       ├─► 是 ──► 欧氏距离（低维）/ 曼哈顿（高维）
    │       └─► 否（方向）──► 余弦距离
    │
    ├─► 集合/标签 ──► 杰卡德距离
    │
    ├─► 等长字符串/二进制 ──► 汉明距离
    │
    └─► 地理坐标 ──► 哈弗辛距离（Haversine）
```

### 场景对照表

| 应用场景 | 推荐距离 | 原因 |
|----------|----------|------|
| 文本语义相似度 | 余弦 | 方向一致即相似 |
| 文档关键词去重 | 杰卡德 | 集合交集比 |
| 用户兴趣匹配 | 余弦 | 关注偏好方向 |
| 图像特征匹配 | 欧氏/余弦 | 取决于特征类型 |
| 基因序列比对 | 汉明 | 差异位点计数 |
| 路径规划 | 曼哈顿 | 网格移动 |
| 异常检测 | 欧氏/马氏 | 偏离程度 |

---

## 第三部分：自我优化升级方案

### 1. 记忆检索优化（核心应用）

#### 当前问题
用户问"之前那个AI宠物项目"时，依赖关键词匹配，可能遗漏语义相关但不完全匹配的内容。

#### 优化方案：引入余弦相似度

```python
# 记忆检索流程优化
def retrieve_memory(query, top_k=5):
    """
    优化前：关键词匹配
    优化后：语义相似度检索
    """
    # 1. 查询向量化
    query_embedding = embed(query)
    
    # 2. 计算与所有历史记忆的余弦相似度
    similarities = []
    for memory in memory_store:
        sim = cosine_similarity(query_embedding, memory.embedding)
        similarities.append((memory, sim))
    
    # 3. 按相似度排序，取top-k
    similarities.sort(key=lambda x: x[1], reverse=True)
    return [m for m, s in similarities[:top_k] if s > THRESHOLD]
```

**效果**：
- "AI宠物项目" ↔ "智能养宠方案"（高相似度）
- "之前那个" ↔ "上次的"（上下文关联）

---

### 2. 去重与合并检测

#### 应用场景
- 用户多次询问相似问题
- 记忆库中存在重复信息
- 文档/笔记去重

#### 优化方案：杰卡德 + 余弦双阈值

```python
def is_duplicate(new_content, existing_contents):
    """
    双指标去重
    """
    new_set = extract_keywords(new_content)
    new_vec = embed(new_content)
    
    for existing in existing_contents:
        # 快速过滤：关键词杰卡德相似度
        exist_set = extract_keywords(existing)
        jaccard_sim = len(new_set & exist_set) / len(new_set | exist_set)
        
        if jaccard_sim > 0.7:  # 关键词高度重合
            # 精确判断：语义余弦相似度
            exist_vec = embed(existing)
            cosine_sim = cosine_similarity(new_vec, exist_vec)
            
            if cosine_sim > 0.85:  # 语义也相似
                return True, existing
    
    return False, None
```

---

### 3. 变化检测与增量更新

#### 应用场景
- 监控文件变化
- 跟踪项目状态变更
- 检测记忆更新需求

#### 优化方案：汉明距离快速比对

```python
def detect_changes(old_state, new_state):
    """
    使用汉明距离检测关键变化
    """
    # 将状态编码为二进制特征
    old_hash = compute_feature_hash(old_state)
    new_hash = compute_feature_hash(new_state)
    
    # 汉明距离 = 变化位数
    distance = hamming_distance(old_hash, new_hash)
    
    if distance == 0:
        return "无变化"
    elif distance < 3:
        return f"微小变化({distance}位)"
    else:
        return f"显著变化({distance}位)，建议更新记忆"
```

---

### 4. 缓存策略优化

#### 应用场景
- 相似问题复用回答
- 工具调用结果缓存
- 计算结果复用

#### 优化方案：分层距离阈值

```python
class SmartCache:
    def __init__(self):
        self.cache = {}
        
    def get(self, query):
        query_vec = embed(query)
        
        for cached_query, cached_result in self.cache.items():
            cached_vec = embed(cached_query)
            distance = cosine_distance(query_vec, cached_vec)
            
            if distance < 0.1:  # 几乎相同
                return cached_result, "exact_match"
            elif distance < 0.3:  # 高度相似
                return self.adapt_result(cached_result, query), "adapted"
        
        return None, None
    
    def adapt_result(self, cached_result, new_query):
        """基于缓存结果适配新查询"""
        # 使用LLM进行结果适配
        pass
```

---

### 5. 多维度相似度评估

#### 应用场景
- 复杂记忆匹配（时间+主题+实体）
- 多因素推荐
- 综合相关性排序

#### 优化方案：加权距离融合

```python
def comprehensive_similarity(query, memory):
    """
    多维度相似度评估
    """
    # 维度1：语义相似度（余弦）
    semantic_sim = 1 - cosine_distance(
        embed(query.text), 
        embed(memory.text)
    )
    
    # 维度2：关键词重叠（杰卡德）
    keyword_sim = 1 - jaccard_distance(
        set(query.keywords),
        set(memory.keywords)
    )
    
    # 维度3：时间衰减
    time_decay = exp(-0.1 * days_ago(memory.timestamp))
    
    # 维度4：实体匹配
    entity_overlap = len(set(query.entities) & set(memory.entities))
    entity_sim = entity_overlap / max(len(query.entities), len(memory.entities))
    
    # 加权融合
    final_score = (
        0.4 * semantic_sim +
        0.2 * keyword_sim +
        0.2 * time_decay +
        0.2 * entity_sim
    )
    
    return final_score
```

---

## 第四部分：实施路线图

### 立即实施（零性能损耗）

| 优化点 | 实现方式 | 预期效果 |
|--------|----------|----------|
| 语义检索概念 | 理解并应用余弦相似度原理 | 更精准的记忆关联 |
| 去重检测 | 关键词杰卡德快速过滤 | 减少重复记忆 |

### 短期实施（轻量级）

| 优化点 | 依赖 | 预期效果 |
|--------|------|----------|
| 向量缓存 | 嵌入模型 | 相似问题快速响应 |
| 变化检测 | 状态哈希 | 智能增量更新 |

### 中期实施（需评估）

| 优化点 | 依赖 | 预期效果 |
|--------|------|----------|
| 语义检索落地 | 向量数据库 | 革命性记忆检索体验 |
| 多维度相似度 | 实体提取 | 全面精准的记忆匹配 |

---

## 关键洞察

### 1. 距离 ≠ 差异
不同距离度量捕捉**不同维度的相似性**：
- 欧氏：空间接近程度
- 余弦：方向一致性
- 杰卡德：集合重叠度
- 汉明：离散差异数

### 2. 组合 > 单一
实际应用中，**组合多种距离**往往效果更好：
- 杰卡德快速过滤 + 余弦精确匹配
- 语义相似度 + 时间衰减 + 实体匹配

### 3. 阈值是关键
距离值本身无意义，**相对排序和阈值判断**才有价值：
- 余弦相似度 > 0.85：高度相似
- 杰卡德相似度 > 0.7：关键词重合
- 汉明距离 < 3：微小变化

---

**结论**：这篇文章虽然技术性强，但其中的**余弦相似度**和**杰卡德距离**直接 applicable 到我的记忆检索和去重优化中。特别是语义检索方案，是升级三层记忆系统的关键技术。

🐾 招财深度学习整理
