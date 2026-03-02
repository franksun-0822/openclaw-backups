# 🤖 AI 自我优化记忆系统 (AI Self-Optimizing Memory)

基于 clawdbot 记忆理念的高级实现，让 AI 助手具备长期学习和自我优化能力。

---

## 🎯 核心升级点 (vs 基础对话记忆)

| 能力 | 基础对话记忆 | AI自我优化记忆 |
|------|-------------|---------------|
| **记忆时长** | 单会话 | 永久持久化 |
| **用户学习** | 无 | ✅ 自动学习偏好 |
| **决策追踪** | 无 | ✅ 记录关键决策 |
| **上下文连续** | 手动 | ✅ 自动感知 |
| **自我改进** | 无 | ✅ 反思优化循环 |
| **置信度评估** | 无 | ✅ 偏好置信度 |

---

## 🧠 五大核心能力

### 1. 长期记忆持久化 (Long-term Memory)

**解决的问题**: 每次对话重启，之前的学习和上下文丢失

**实现方式**:
- 所有数据存储在 `~/.openclaw/ai_memory/`
- 自动保存用户偏好、决策、上下文
- 跨会话保持连续性

```python
# AI 自动记录
ai_memory.learn_preference(
    category='output_format',  # 输出格式
    key='style',               # 具体项
    value='structured_report', # 偏好值
    confidence=0.8             # 置信度
)
```

### 2. 用户偏好学习 (User Preference Learning)

**自动学习的偏好类型**:
- **输出格式**: 结构化报告 / 简洁回答 / 代码示例
- **技术深度**: 详细解释 / 概念概述 / 实操步骤
- **沟通风格**: 正式 / 轻松 / 技术向
- **响应速度**: 快速 / 详细 / 交互式

**学习机制**:
```
观察用户行为 → 推断偏好 → 记录(置信度0.5) → 重复确认 → 提升置信度
```

**示例**:
- 用户多次要求"详细解释" → 学习 `detail_level: high`
- 用户经常要求代码 → 学习 `include_code: true`
- 用户偏好报告式输出 → 学习 `style: structured_report`

### 3. 重要决策记录 (Decision Tracking)

**记录内容**:
- 决策背景 (为什么做这个决定)
- 决策内容 (具体选择了什么)
- 决策理由 (为什么选择这个)
- 备选方案 (考虑了哪些替代)
- 后续结果 (决策效果如何)

**已记录的决策示例**:
1. **权限配置决策**: 授予AI最高设备权限
2. **同步策略决策**: 每天21:00自动同步Cubox
3. **分类策略决策**: 精确匹配17个主题，无"其他"类别
4. **备忘录集成决策**: 完整的CRUD能力

### 4. 上下文连续性感知 (Context Continuity)

**保持的上下文信息**:
- 会话摘要
- 关键决策点
- 未完成任务
- 用户情绪状态
- 时间线

**应用场景**:
```
用户: "继续刚才的任务"
AI: "好的，刚才我们在配置OpenClaw远程接入，已完成SSH/VNC设置，
     还剩下摄像头权限配置未完成，是否继续？"
```

### 5. 自我改进反馈循环 (Self-Improvement Loop)

**反思内容包括**:
- 高频命令识别 (建议创建快捷方式)
- 错误模式分析 (提醒改进)
- 未完成任务追踪 (主动提醒)
- 用户满意度推断 (从反馈中学习)

**优化建议示例**:
```
检测到高频使用 'clawnotes list'，建议创建快捷命令 'cnl'
会话 xxx 有未完成任务: 石墨文档API Key申请
检测到 5 个相似错误，建议回顾并改进
```

---

## 📁 文件结构

```
~/.openclaw/ai_memory/
├── user_preferences.json      # 用户偏好库
├── important_decisions.json   # 重要决策记录
├── context_windows.json       # 会话上下文
├── interaction_patterns.json  # 交互模式
├── self_reflection.json       # 自我反思历史
└── memory_report_YYYYMMDD.md  # 定期报告
```

---

## 🚀 使用方法

### 查看完整报告
```bash
python3 ~/.openclaw/workspace/.pi/ai_self_optimizing_memory.py report
```

### 查看用户偏好
```bash
# 查看所有偏好
python3 ~/.openclaw/workspace/.pi/ai_self_optimizing_memory.py prefs

# 查看特定类别偏好
python3 ~/.openclaw/workspace/.pi/ai_self_optimizing_memory.py prefs --category output_format
```

### 查看重要决策
```bash
python3 ~/.openclaw/workspace/.pi/ai_self_optimizing_memory.py decisions
```

### 查看活跃上下文
```bash
python3 ~/.openclaw/workspace/.pi/ai_self_optimizing_memory.py contexts
```

### 生成自我反思
```bash
python3 ~/.openclaw/workspace/.pi/ai_self_optimizing_memory.py reflect
```

---

## 💡 实际应用场景

### 场景 1: 个性化响应

**对话 1** (上周):
```
用户: "给我详细的技术方案"
AI: 提供详细技术方案...
AI内部: learn_preference('output_format', 'detail_level', 'high')
```

**对话 2** (今天):
```
用户: "分析一下这个方案"
AI: (检测到用户偏好详细输出)
AI: "我将从技术架构、实现步骤、风险评估三个维度详细分析..."
```

### 场景 2: 任务连续性

**对话 1**:
```
用户: "帮我设置石墨文档API"
AI: 设置步骤...
用户: "下次继续" (中断)
AI内部: create_context_window('session_1', '石墨文档API设置')
AI内部: update_context('session_1', task='石墨文档API Key申请')
```

**对话 2** (3天后):
```
用户: "继续"
AI: "好的，继续完成石墨文档API Key申请。
     上次我们完成了ShimoDoc客户端创建，
     现在需要您在开发者平台申请API Key。
     需要我帮您打开申请页面吗？"
```

### 场景 3: 决策追踪与优化

**决策记录**:
```python
record_decision(
    context="Cubox同步策略",
    decision="每天晚上21:00自动同步",
    reasoning="平衡实时性和资源消耗",
    alternatives=["每小时同步", "手动同步"]
)
```

**后续优化**:
```
1周后反思:
- 用户反馈: "同步有点晚，早上想看昨天的收藏"
- 决策调整: 改为早上8:00同步
- 记录结果: update_decision_outcome('同步时间', '用户建议调整为早上')
```

---

## 🔧 集成到现有工作流

### 与 ClawNotes 集成
```python
# 创建备忘录时记录上下文
ai_memory.update_context(
    session_id=current_session,
    key_point='用户关注投资网站整理',
    task='完成Cubox投资类文章整理'
)
```

### 与 CuboxSync 集成
```python
# 同步完成后记录决策
ai_memory.record_decision(
    context="Cubox同步",
    decision=f"同步了 {count} 篇文章到 {topic}",
    reasoning="基于关键词匹配和语义分析"
)
```

### 与 ConversationMemory 集成
```python
# 对话结束时保存关键信息
conv_summary = conversation_memory.generate_summary()
ai_memory.create_context_window(
    session_id=session_id,
    summary=conv_summary,
    key_points=extracted_points,
    unfinished_tasks=pending_tasks
)
```

---

## 📊 记忆系统演进路线

### Phase 1: 基础记忆 (已完成 ✅)
- 对话历史记录
- 简单关键词搜索

### Phase 2: 自我优化 (当前 🎯)
- 用户偏好学习
- 决策记录追踪
- 上下文连续性
- 自我反思循环

### Phase 3: 预测性智能 (未来)
- 预测用户需求
- 主动建议优化
- 自动化任务执行
- 跨系统协调

---

## 🎉 总结

**AI 自我优化记忆系统** 让助手从"一次性工具"进化为"持续学习的伙伴":

1. **越用越懂你**: 自动学习你的偏好和习惯
2. **永不遗忘**: 重要决策和上下文永久保存
3. **主动优化**: 从交互中发现改进机会
4. **无缝衔接**: 对话中断后也能完美接续

**这是从 "AI 工具" 到 "AI 伙伴" 的关键进化！** 🚀

---

*系统已初始化，数据保存在: ~/.openclaw/ai_memory/*
