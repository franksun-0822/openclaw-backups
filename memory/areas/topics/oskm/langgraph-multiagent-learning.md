# LangGraph多Agent协作系统 - 深度学习笔记

> 原文：https://www.cnblogs.com/myshare/p/19645510  
> GitHub：https://github.com/sslovett/planMultiAgent  
> 分析：招财 🐾  
> 技术栈：FastAPI / LangGraph / LangChain / React / TypeScript

---

## 一、核心架构：Supervisor + Worker 并行协作

### 架构全景图

```
用户输入
    ↓
┌─────────────────────────────────────────┐
│  Supervisor Node（双层路由）             │
│  ├── 第一层：关键词快速匹配（O(n)）       │
│  └── 第二层：LLM精确判断（按需触发）      │
└──────────────┬──────────────────────────┘
               ↓
        ┌──────┴──────┐
   单任务 │             │ 多任务
   直连   │             │ Send API并行fan-out
        ↓             ↓
   Worker Agent    [Agent A] [Agent B] [Agent C]
   (ReAct子图)       └────────┬────────┘
                              ↓ Reducer聚合
                        ┌─────────────┐
                        │ Synthesizer │
                        │ 结果汇总     │
                        └──────┬──────┘
                               ↓
                        SSE流式输出
```

### 三层节点职责

| 节点 | 职责 | 核心技术 |
|------|------|----------|
| **Supervisor** | 意图识别、任务分解、路由决策 | 关键词匹配 + LLM判断 |
| **Worker Agent** | 执行具体任务 | ReAct子图（Reason→Act→Observe） |
| **Synthesizer** | 结果聚合与流式输出 | 单结果透传/多结果LLM汇总 |

---

## 二、关键技术深度解析

### 1. AgentState：自定义Reducer解决并行fan-in

**核心问题**：多个Agent同时写同一个state字段，如何避免覆盖？

**解决方案**：Annotated + Reducer函数

```python
def _reset_on_empty(existing: list, new: list) -> list:
    """
    自定义列表Reducer：
    - 空列表 → 清除旧数据（每轮重置）
    - 非空 → 追加合并（并行fan-in安全）
    """
    if not new:
        return []
    return existing + new

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    agent_outputs: Annotated[list, _reset_on_empty]  # 自定义Reducer
    next_agents: List[str]
    collaboration_mode: str  # "single" | "parallel"
```

**关键点**：LangGraph保证Reducer操作的原子性，无需手动加锁。

---

### 2. Supervisor双层路由策略

**性能对比**：

| 场景 | 路由方式 | 延迟 |
|------|----------|------|
| "查北京到上海高铁" | 关键词直连 | 0ms |
| "上海天气" | 关键词直连 | 0ms |
| "查班次顺便看天气" | LLM判断并行 | ~500ms |
| "这个可以退吗" | LLM兜底分析 | ~500ms |

**实现逻辑**：
```python
def _analyze_task(query: str, ...) -> dict:
    # 第一层：关键词快速匹配（80%+请求命中）
    matched_tools = registry.match_by_keywords(query)
    
    if matched_tools:
        if len(matched_tools) == 1:
            return {"mode": "single", ...}  # 唯一匹配
        if priority_diff_clear:
            return {"mode": "single", ...}  # 优先级明显领先
        return _analyze_with_llm(...)  # 同优先级冲突，LLM判断
    
    # 第二层：LLM兜底分析
    return _analyze_with_llm(...)
```

**设计智慧**：80%日常请求走第一层，零LLM开销。

---

### 3. Send API：真正的并行fan-out

**核心代码**：
```python
from langgraph.types import Send

def route_after_supervisor(state: AgentState):
    next_agents = state.get("next_agents", [])
    
    if len(next_agents) == 1:
        return next_agents[0]  # 单任务直连
    
    # 多任务 → Send API并行fan-out
    return [Send(agent, state) for agent in next_agents]
```

**延迟优化**：
- 串行执行：T1 + T2 + T3
- Send并行：max(T1, T2, T3)

---

### 4. Worker Agent：ReAct子图 + 流式双模态

**单/多Agent输出策略区分**：

| 场景 | 策略 | 原因 |
|------|------|------|
| 单Agent | `astream_events`逐token推送 | 用户只等一个任务，尽快看到第一个token |
| 多Agent | `ainvoke`收集完整结果 | 避免多路结果交错，由Synthesizer统一汇总 |

**过滤工具调用token**：
```python
async for event in compiled_agent.astream_events(...):
    if event["event"] == "on_chat_model_stream":
        chunk = event["data"]["chunk"]
        # 关键：过滤tool_call_chunks，只推送最终回复
        if content and not getattr(chunk, "tool_call_chunks", []):
            writer({"type": "content_stream", ...})
```

---

### 5. ToolRegistry：插件化扩展

**注册示例**：
```python
registry.register(
    name="ticket_search",
    display_name="智慧出行",
    keywords=["火车", "班次", "高铁", "飞机", "航班"],
    tool_class=TicketSearchTool,
    priority=2,
    required_params=["departure", "destination"],
    context_field="ticket_context",  # 自动填充AgentState
)
```

**扩展新Agent三步走**：
1. 创建LangChain Tool类
2. 注册到ToolRegistry
3. 添加系统Prompt

**零代码改动工作流**。

---

### 6. SSE流式协议设计

**后端事件类型**：

| 事件 | 触发时机 | 用途 |
|------|----------|------|
| `session_id` | 请求开始 | 会话标识 |
| `thinking_start` | 思考链启动 | UI状态切换 |
| `thinking_stream` | 每个思考步骤 | 实时显示Agent思考过程 |
| `content_stream` | 回复token | 流式显示答案 |
| `response_end` | 完整响应结束 | 清理状态 |

**前端终端风格UI**：
- 时间戳（01:032格式）
- 操作类型标签（分析/搜索/执行/完成）
- Agent彩色标识
- 流式光标动画

---

### 7. 会话管理：MemorySaver零代码持久化

```python
# 编译时注入checkpointer
checkpointer = MemorySaver()
compiled = workflow.compile(checkpointer=checkpointer)

# 运行时通过thread_id区分会话
config = {"configurable": {"thread_id": session_id}}
```

**自动实现**：
- 多轮对话历史管理
- 会话状态持久化
- 下次自动加载

---

## 三、踩坑实录与解决方案

| 坑点 | 现象 | 解决方案 |
|------|------|----------|
| **并行Agent结果覆盖** | agent_outputs只有后完成的Agent结果 | 自定义Reducer：`Annotated[list, _reset_on_empty]` |
| **astream_events乱码** | 收到工具参数token碎片 | 过滤`tool_call_chunks` |
| **Python 3.10 contextvars失效** | Worker Agent思考链丢失 | 封装`get_writer(config)`手动注入 |
| **MemorySaver跨轮污染** | 第二轮混入第一轮结果 | Supervisor每轮返回`agent_outputs: []`触发清空 |
| **stream_mode消息重复** | 同一条消息推送多次 | 改用`stream_mode="custom"`手动控制 |

---

## 四、设计原则总结

1. **职责单一**：Supervisor只路由，Worker只执行，Synthesizer只汇总（每节点<100行）
2. **并行优先**：Send API实现真正并行，延迟从T1+T2降至max(T1,T2)
3. **插件化扩展**：ToolRegistry解耦，添加Agent零代码改动
4. **流式体验**：首token延迟控制在1-2秒

---

## 五、适合我的优化建议

### 1. 引入双层路由思想（立即适用）

**当前**：直接处理用户请求

**优化**：轻量级意图识别层
```
用户输入 → 关键词快速匹配 → 确定响应模式
              ↓ 不匹配
          LLM意图识别（复杂场景）
```

**应用场景**：
- "继续" → 识别为上下文延续，无需重新分析
- "总结一下" → 识别为汇总请求，触发特定模板
- "用表格" → 识别为格式偏好，自动切换输出

---

### 2. 工具调用模式借鉴（架构升级）

**当前**：单轮工具调用

**优化**：ReAct循环模式
```
Reason（分析需求）→ Act（调用工具）→ Observe（观察结果）
         ↑___________________________________________|
              循环直到满足终止条件
```

**应用场景**：复杂调研任务
1. 分析：需要搜索哪些信息
2. 执行：调用搜索工具
3. 观察：结果是否充分
4. 判断：继续搜索 or 汇总输出

---

### 3. 流式输出体验优化（前端增强）

**当前**：一次性返回结果

**优化**：思考链可视化
```
01:032 分析    识别用户意图...
02:156 完成    确认为技术调研请求
03:201 执行    调用搜索工具...
04:350 完成    获取搜索结果
05:920 汇总    生成结构化报告
```

**价值**：用户感知系统"正在工作"，提升等待体验。

---

### 4. 记忆检索引入Reducer模式（性能优化）

**当前**：简单的关键词匹配

**优化**：Annotated Reducer聚合多源记忆
```python
class MemoryState(TypedDict):
    # 向量检索结果
    semantic_results: Annotated[list, merge_results]
    # 关键词检索结果  
    keyword_results: Annotated[list, merge_results]
    # 实体关联结果
    entity_results: Annotated[list, merge_results]
    # 最终融合排序
    merged_context: str
```

**优势**：并行检索多路记忆，Reducer自动聚合去重。

---

### 5. 会话状态管理优化（长期规划）

**当前**：每次加载全部历史

**优化**：MemorySaver式分层加载
```
活跃会话：完整state（内存）
近期会话：压缩摘要（本地缓存）
历史会话：归档存储（按需加载）
```

**价值**：减少Token消耗，提升启动速度。

---

## 六、与我当前架构的对比

| 维度 | planMultiAgent | 招财当前架构 |
|------|----------------|-------------|
| **架构模式** | Supervisor+Worker并行 | 单Agent串行 |
| **路由策略** | 双层（关键词+LLM） | 直接处理 |
| **任务执行** | Send API并行 | 顺序执行 |
| **流式输出** | SSE+思考链可视化 | 一次性返回 |
| **状态管理** | MemorySaver持久化 | 文件系统 |
| **扩展性** | ToolRegistry插件化 | 硬编码 |

**优先级建议**：
1. 🔥 双层路由（关键词快速通道）- 立即可用
2. 📊 流式思考链 - 提升体验
3. 🔄 ReAct循环 - 复杂任务
4. 💾 MemorySaver - 长期优化

---

**核心洞察**：多Agent协作的本质是**职责分离+并行执行+智能路由**。对我的启发是：复杂任务可以内部分解为多个"虚拟Agent"角色（分析师、检索员、汇总员），提升处理质量和效率。

🐾 招财深度学习整理
