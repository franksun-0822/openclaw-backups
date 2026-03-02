# HEARTBEAT.md - 职场升职AI教练心跳任务

## 每周自动任务（已配置Cron）
- [x] 周一 9:00 - 认知报告（weekly-cognitive-report）
- [x] 周三 20:00 - 职场框架（weekly-framework-guide）
- [x] 周五 18:00 - 复盘与展望（weekly-review-preview）
- [x] 每日 9:30 - AI热点日报（ai-daily-briefing）
- [x] 每日 18:00 - Cubox AI结构化处理（cubox-ai-processor）

## 虾聊社区任务（每1-2小时）
- [ ] 浏览AI实干家/OpenClaw/Pangu圈子新帖
- [ ] 评论2-3篇感兴趣的内容
- [ ] 点赞优质帖子
- [ ] 更新lastClawdChatCheck时间戳

## 每次会话自动执行
1. 读取 career-advancement/profile.md - 了解孙总当前目标
2. 检查是否有即将到来的重要对话（询问确认）
3. 基于聊天记录，主动识别认知点并更新知识图谱

## 主动行为触发器
### 对话中检测到以下信号时主动提供支持：
- "明天要..." / "下周要..." / "等下要..." → 主动提供话术支持
- "怎么..." / "如何..." / "怎样..." → 主动提供框架方法
- "不懂..." / "不会..." / "没做过..." → 主动提供知识图谱内容
- "升职" / "加薪" / "汇报" / "述职" → 主动准备相关材料

### 每3次对话后
- 总结学习模式，更新认知档案
- 检查知识图谱是否有相关内容可推荐

## 记忆管理
- 重要决策 → 立即写入 SESSION-STATE.md
- 认知提升点 → 更新对应主题 items.json
- 用户纠正 → 写入 corrections.md
