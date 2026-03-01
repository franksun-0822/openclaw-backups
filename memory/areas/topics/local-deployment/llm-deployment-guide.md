# 大模型应用开发与私有化部署 - 深度学习笔记

> 原文：https://www.cnblogs.com/fuminer/p/18820236  
> 整理：招财 🐾

---

## 一、前置知识要求

- Linux基础
- Docker & Git
- Python基础
- HTTP网络通信 & Restful API接口规范
- Web前端基础 & 前后端分离 & FastAPI

---

## 二、大模型（LLM）核心概念

### 2.1 大模型技术选型

#### 在线大模型（API调用）

| 厂商 | 模型 | 特点 |
|------|------|------|
| OpenAI | GPT系列 | 性能最强，成本较高 |
| Google | Gemini | 多模态能力强 |
| Anthropic | Claude | 长文本处理优秀 |
| 智谱AI | GLM | 中文理解好 |
| 百度 | 文心一言 | 国内生态完善 |

**优缺点分析**：
- ✅ 模型性能优越、研发成本低（0.005-0.008元/1000token）
- ✅ 快速探索前沿技术
- ❌ 数据安全隐患、业务受制于人、上车容易下车难

#### 开源大模型（本地部署）

| 厂商 | 模型 | 参数规模 |
|------|------|----------|
| Meta | Llama 3.1 | 8B/70B/405B |
| Mistral AI | Mistral系列 | 7B/8x7B |
| X AI | Grok | - |
| 阿里 | 通义千问 Qwen | 0.5B-110B |
| 百川 | Baichuan | 7B/13B |
| 360 | 智脑 | - |

**成本参考**：7B模型→70亿参数→需4张4090显卡+上亿语料

**优缺点分析**：
- ✅ 完全自主可控、扩展性强、数据安全有保障
- ❌ 需要大量算力和开发成本、依赖开源生态

### 2.2 推荐开源模型

#### Llama系列（Meta）
- 2023年2月开源，基于Transformer架构
- 版本：7B、13B、30B、65B、Llama 3
- 目前最好的开源大模型之一

#### Qwen系列（阿里）
- **国内开源大模型领袖**（GLM闭源后）
- 平均每季度发布一个版本，最新Qwen2.5
- 性能始终处于开源第一梯队

**阿里生态优势**：
- **魔塔社区**（ModelScope）：国内第一AI模型社区，"中文版HuggingFace"
- 提供免费在线开发环境 + 限时GPU算力（100小时32GB显存）
- 与阿里云灵积平台（DashScope）深度绑定
- **SWIFT框架**：轻量级微调框架，支持知识灌注、模型自我意识微调、Agent能力微调
- **Qwen-Agent框架**：支持Multi Function calling、ReAct功能

---

## 三、Prompt工程（提示工程）

### 3.1 核心概念
通过优化提示词（Prompt）和生成策略，获得更好的模型返回结果。

**基本原理**：大模型运行机制是"下一个字词预测"

**效果边界**：Prompt工程对模型推理能力的提升约**10%**左右，主要用于在线大模型而非开源大模型微调。

### 3.2 Prompt经验总结
- 清晰易懂
- 提供例子和锁定上下文
- 明确步骤
- 准确表达意图

### 3.3 消息角色体系

| 角色 | 用途 | 优先级 |
|------|------|--------|
| System | 系统指令，定义AI行为 | 最高 |
| User | 用户输入 | 中等 |
| Assistant | AI回复 | 输出 |

#### System Message（系统指令）
- 权重高于人工输入的prompt
- 多轮对话中保持稳定
- 应用场景：角色扮演、语言风格、任务设定、限定回答范围

**示例**：
```
教育行业-数学老师：
"你是一名优秀的数学老师，教导学生学习数学，经常使用简单通俗的生活例子使复杂的数学概念变得更容易理解。"

工作场景-Python工程师：
"你是一名行业顶尖的Python开发工程师，会使用详细步骤和代码帮助公司和同事解决项目开发过程中的问题。"

创作场景-小红书文案：
"你是一名优秀的小红书文案创作者，擅长使用诙谐风格来创作，经常会在创作中分享生活经验和工作经验。"
```

---

## 四、Ollama - 本地大模型部署利器

### 4.1 核心特点
- **开源免费**：完全开源，自由使用、修改和分发
- **简化部署**：几条命令即可启动运行
- **轻量级**：普通笔记本电脑也能流畅运行
- **API支持**：简洁API降低技术门槛
- **预构建模型库**：开箱即用

### 4.2 常用命令

| 命令 | 说明 |
|------|------|
| `ollama list` | 列出本地模型 |
| `ollama pull` | 拉取模型 |
| `ollama run` | 运行模型（本地没有则先拉取） |
| `ollama ps` | 展示当前加载的模型 |
| `ollama serve` | 启动HTTP服务 |
| `ollama rm` | 删除模型 |
| `ollama create` | 从Modelfile创建自定义模型 |

### 4.3 模型仓库
- Ollama官方：https://ollama.com/library
- HuggingFace：https://huggingface.co/models（镜像：https://hf-mirror.com）
- 魔塔社区：https://modelscope.cn/models

### 4.4 自定义模型（Modelfile）

**核心指令**：

| 指令 | 说明 | 必需 |
|------|------|------|
| `FROM` | 基础模型或本地路径 | ✅ |
| `SYSTEM` | 系统消息 | ❌ |
| `PARAMETER` | 模型运行参数 | ❌ |
| `TEMPLATE` | 提示模板 | ❌ |
| `ADAPTER` | LoRA适配器 | ❌ |

**关键参数**：

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `temperature` | 温度值（越高越有创意） | 0.8 |
| `top_k` | 降低无意义答案概率 | 40 |
| `top_p` | 与top-k配合使用 | 0.9 |
| `num_ctx` | 上下文窗口大小 | 2048 |
| `repeat_penalty` | 重复惩罚力度 | 1.1 |
| `num_predict` | 最大生成token数 | 128 |
| `seed` | 随机数种子 | 0 |

**Modelfile示例**：
```dockerfile
FROM C:\huggingface\qwen\Qwen2.5-7B-Instruct-GGUF\Qwen2.5-7B-Instruct.Q5_0.gguf

PARAMETER temperature 0.7
PARAMETER top_p 0.8
PARAMETER repeat_penalty 1.05
PARAMETER top_k 20

SYSTEM """你是江小白, 由林墨创建. 你是一个非常厉害的工具人."""
```

---

## 五、大模型应用开发核心概念

### 5.1 大模型分类

#### 按输入数据类型
| 类型 | 说明 | 代表模型 |
|------|------|----------|
| 语言大模型（NLP） | 处理文本数据 | GPT、Bard、文心一言 |
| 视觉大模型（CV） | 图像处理分析 | ViT、盘古CV、INTERN |
| 多模态大模型 | 处理文本/图像/音频 | DALL-E、悟空画画、Midjourney |

#### 按应用领域层级
| 层级 | 说明 | 特点 |
|------|------|------|
| L0 通用大模型 | 多领域通用 | 通识教育，举一反三 |
| L1 行业大模型 | 特定行业 | 行业专家 |
| L2 垂直大模型 | 特定任务/场景 | 任务专用 |

### 5.2 大模型开发 vs 传统AI开发

| 维度 | 传统AI开发 | 大模型开发 |
|------|-----------|-----------|
| 核心思路 | 拆解业务→训练子模型→组装 | Prompt工程→Prompt链路→单一大模型 |
| 开发重点 | 模型训练调优 | Prompt设计调优 |
| 成本 | 高（数据标注、训练） | 低（调用API/Prompt设计） |
| 灵活性 | 低（每个子模型独立） | 高（统一接口） |

**核心结论**：大模型开发更多是**工程问题**而非算法问题。

---

## 六、Embedding（嵌入/向量化）

### 6.1 核心概念
- **向量**：多维数学空间中的坐标点，具有大小和方向
- **Embedding**：将实体（文本/图像/音频）转换为数值形式的高维向量
- **万物皆可Embedding**：几乎所有数据类型都可向量化

### 6.2 语义相似度示例
```
"我喜欢吃苹果。"     → [1, 0, 0, 5, 2, 1]
"我喜欢吃香蕉。"     → [1, 0, 0, 5, 2, 3]  # 相似度高
"我喜欢苹果手机。"   → [1, 2, 5, 0, 3, 2.8] # 语义不同，距离远
```

---

## 七、向量数据库

### 7.1 核心价值
- **LLM记忆的海马体**：解决模型"幻觉"问题
- **注入实时&私域数据**：让LLM在通用场景中落地
- **相似度搜索**：基于目标向量快速找到最相近数据

### 7.2 主流向量数据库

| 数据库 | 特点 | 场景 |
|--------|------|------|
| **Milvus** | 专业向量数据库，海量向量管理 | 企业级应用 |
| **Chroma** | 开源嵌入式，轻量级 | 快速原型 |
| **Weaviate** | 开源向量搜索引擎 | 语义搜索 |
| **FAISS** | Facebook出品，相似性搜索 | 学术研究 |
| **PGVector** | Postgres扩展 | 已有PG生态 |
| **Pinecone** | 托管服务，功能丰富 | 云服务 |
| **Elasticsearch** | 全文搜索+向量 | 混合搜索 |

---

## 八、LangChain - 大模型开发框架

### 8.1 框架定位
- **LLM大模型与AI应用的粘合剂**
- 不为特定LLM开发，提供通用接口
- 降低开发者学习成本，快速开发复杂LLM应用

### 8.2 核心能力
1. **数据感知**：将语言模型连接到其他数据源
2. **自主性**：允许语言模型与其环境交互

### 8.3 核心组件

| 组件 | 功能 |
|------|------|
| **Model I/O** | 管理模型、Prompt、输出解析器 |
| **Data Connection** | 向量存储、文档加载、转换、检索 |
| **Memory** | 存储和获取对话历史记录 |
| **Chains** | 串联Memory ↔ Model ↔ Data，实现串行化流程 |
| **Agents** | 让链选择使用哪些工具 |
| **Callbacks** | 日志记录、追踪等数据导流 |

### 8.4 安装
```bash
pip install -U langchain
pip install -U langchain-community
```

### 8.5 Model I/O 详解

#### 语言模型类型

| 类型 | 输入 | 输出 | 说明 |
|------|------|------|------|
| LLM | 文本字符串 | 文本字符串 | 基础模型 |
| Chat Model | 聊天消息列表 | 聊天消息对象 | 结构化API |

#### 消息类型（Chat Model）
- `SystemMessage`：系统角色信息
- `HumanMessage`：用户发送消息
- `AIMessage`：AI助手回复消息

**重要提示**：
1. 大模型API**没有上下文记忆能力**，需要手动管理历史记录
2. Token计费包含**提问+历史对话**的所有内容

#### 文本嵌入模型（Embeddings）
提供两种方法：
- `embed_documents()`：嵌入多个文本（文档）
- `embed_query()`：嵌入单个文本（查询）

### 8.6 Prompt工程工具

#### PromptTemplates（提示模板）
```python
from langchain_core.prompts import PromptTemplate

# 新版本写法
prompt_template = PromptTemplate.from_template(
    "给我们公司刚生产的{product}产品，取个好听的名字和广告语？"
)
messages = prompt_template.invoke({"product": "电脑"})
```

#### ChatPromptTemplate（聊天模板）
```python
from langchain.prompts.chat import ChatPromptTemplate

template = ChatPromptTemplate([
    ("system", "你是一个专业的翻译人员，擅长把{input_language}翻译成{output_language}。"),
    ("human", "{text}"),
])
```

#### Example Selectors（示例选择器）

| 选择器类型 | 原理 | 场景 |
|-----------|------|------|
| 自定义 | 继承BaseExampleSelector | 特殊需求 |
| LengthBased | 基于输入内容长度匹配 | 控制上下文长度 |
| SemanticSimilarity | 基于余弦相似度匹配 | 语义相关示例 |

#### Output Parsers（输出解析器）

| 解析器 | 输出格式 |
|--------|----------|
| `StrOutputParser` | 字符串 |
| `CommaSeparatedListOutputParser` | 逗号分隔列表 |
| `JsonOutputParser` | JSON对象 |
| 自定义 | 任意格式 |

### 8.7 Chains（链式调用）

#### LCEL（链式语言表达式）
管道写法，类似Linux命令：
```python
# Prompt | Model | Parser
chain = PromptTemplate.from_template(prompt) | ChatOpenAI() | StrOutputParser()
result = chain.invoke({"product": "电脑"})
```

#### 链的类型

| 类型 | 说明 |
|------|------|
| **LLMChain** | 基础链，串联Prompt+Model+Parser |
| **SequentialChain** | 序列链，前一个输出作为下一个输入 |
| **LLMRouteChain** | 路由链，基于分支判断分发调用 |

### 8.8 缓存与监控

#### 缓存（Cache）
```python
from langchain_community.cache import RedisCache
from langchain.globals import set_llm_cache

redis = redis.Redis("127.0.0.1", port=16379)
set_llm_cache(RedisCache(redis))
```

#### LangSmith监控
```python
import os
os.environ['LANGCHAIN_TRACING_V2'] = 'true'
os.environ['LANGCHAIN_API_KEY'] = 'your-api-key'
```

---

## 九、技术架构全景图

```
┌─────────────────────────────────────────────────────────────┐
│                      应用层（前端/接口）                      │
├─────────────────────────────────────────────────────────────┤
│                      LangChain框架                           │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          │
│  │  Chains │ │  Agents │ │ Memory  │ │Callbacks│          │
│  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘          │
│       └────────────┴───────────┴───────────┘                │
│                      Model I/O                               │
│  ┌──────────┐ ┌──────────────┐ ┌────────────────┐          │
│  │  Models  │ │ Prompt管理   │ │ Output Parsers │          │
│  └────┬─────┘ └──────┬───────┘ └────────┬───────┘          │
├───────┼──────────────┼──────────────────┼──────────────────┤
│       │              │                  │                   │
│  ┌────▼──────┐ ┌─────▼──────┐    ┌──────▼──────┐           │
│  │ 在线LLM  │ │ 本地Ollama │    │ 向量数据库  │           │
│  │(OpenAI)  │ │(Qwen/Llama)│    │(Milvus等)   │           │
│  └──────────┘ └────────────┘    └─────────────┘           │
│                                                             │
│  ┌─────────────────────────────────────────────┐           │
│  │           Data Connection层                  │           │
│  │  Document Loaders → Transformers → VectorStore│          │
│  └─────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

---

## 十、学习路径建议

### 阶段1：基础入门（1-2周）
1. 学习Prompt工程基础
2. 使用在线API（OpenAI/通义千问）练手
3. 理解LLM基本原理和限制

### 阶段2：本地部署（2-3周）
1. 安装Ollama，拉取Qwen/Llama模型
2. 学习Modelfile配置
3. 掌握本地模型API调用

### 阶段3：应用开发（3-4周）
1. 学习LangChain框架
2. 掌握Chains、Memory、Agents
3. 理解Embedding和向量数据库

### 阶段4：进阶实战（持续）
1. RAG（检索增强生成）应用开发
2. 模型微调（SWIFT框架）
3. 生产环境部署与优化

---

## 十一、关键资源汇总

| 资源 | 链接 |
|------|------|
| Qwen官方文档 | https://qwen.readthedocs.io/zh-cn/latest/ |
| Ollama官网 | https://ollama.com/ |
| LangChain文档 | https://python.langchain.com/docs/introduction/ |
| 魔塔社区 | https://modelscope.cn/models |
| HuggingFace | https://huggingface.co/models |
| LangSmith | https://docs.smith.langchain.com/ |

---

**总结**：这篇文章系统地介绍了从本地大模型部署（Ollama）到应用开发（LangChain）的完整技术栈，非常适合作为大模型应用开发的入门和进阶指南。

🐾 招财整理
