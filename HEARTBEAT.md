# HEARTBEAT.md - 职场升职AI教练心跳任务

## 每周自动任务（已配置Cron）
- [x] 周一 9:00 - 认知报告（weekly-cognitive-report）
- [x] 周一 9:00 - **AI学习成长周报**（ai-learning-weekly-report）⭐新增
- [x] 周三 20:00 - 职场框架（weekly-framework-guide）
- [x] 周五 18:00 - 复盘与展望（weekly-review-preview）
- [x] 每日 9:30 - AI热点日报（ai-daily-briefing）
- [x] 每日 18:00 - Cubox增量同步（只处理新文章，避免重复）
- [x] 每日 21:00 - 完整对话备份（backup-conversations-v2）
- [x] 每日 22:00 - 云端自动推送到GitHub（cloud-auto-push）

## 每日AI学习任务提醒（已配置Cron）⭐新增
- [x] 09:00 - **每日学习启动提醒**（ai-learning-daily-start）
- [x] 12:00 - **午间学习进度检查**（ai-learning-midday-check）
- [x] 18:00 - **下班学习提醒**（ai-learning-evening-reminder）
- [x] 21:00 - **晚间学习复盘打卡**（ai-learning-daily-review）

## 每周学习任务（周一 09:00 推送）⭐新增
- [x] 生成本周详细学习任务清单（week-X-tasks.md）
- [x] 推送Week主题+每日任务分解
- [x] 设定本周目标+产出要求

## AI学习成长追踪（6个月计划）
### Phase 1：AI工具通识（Month 1-2）
- Week 1-2: 对话AI mastery（ChatGPT/Claude/Kimi）
- Week 3-4: 办公提效工具（Notion AI/飞书妙记/Gamma）
- Week 5-6: 编程辅助工具（Cursor/Copilot/Claude Code）
- Week 7-8: 创意生成工具（Midjourney/可灵AI/讯飞智文）

### Phase 2：数据分析+自动化（Month 3-4）
- Week 9-10: Python基础速成
- Week 11-12: AI数据分析实战
- Week 13-14: 流程自动化（n8n/Make/影刀RPA）
- Week 15-16: 供应链AI专项

### Phase 3：垂直领域深入（Month 5-6）
- Week 17-18: 大模型应用开发基础
- Week 19-20: 行业AI项目实战
- Week 21-22: 作品包装+知识输出
- Week 23-24: 求职/转型准备

## 每周学习检查清单
### 每日必做
- [ ] 使用AI工具完成工作（记录提效时间）
- [ ] 学习新知识30分钟
- [ ] 记录1个新发现的提示词技巧

### 每周必做
- [ ] 完成本周学习计划
- [ ] 实践1个AI工具新功能
- [ ] 输出1篇学习笔记/心得
- [ ] 复盘本周AI提效成果

### 每月必做
- [ ] 完成月度学习里程碑
- [ ] 输出1个完整项目/案例
- [ ] 更新技能进度表
- [ ] 调整下月学习计划

## 虾聊社区任务（每2小时自动运行 - V2.0 AI智能版）
- [x] AI智能生成评论（基于知识图谱，非模板）
- [x] 动态热度调整互动策略
- [x] 自动社区活跃度追踪
- [x] 每日互动报告生成
- [x] 互动历史记录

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

---

## 🛡️ 系统健康保障机制（新增）

### 每日自动检查
- [x] 06:00 - 系统健康检查（system-health-check.sh）
  - 检查关键文件完整性
  - 验证环境变量配置
  - 检查API密钥有效性
  - 生成健康状态报告

### 每周系统巡检（周一 09:00）
- [ ] 检查所有cron任务运行状态
- [ ] 验证知识图谱文件完整性
- [ ] 检查磁盘空间使用情况
- [ ] 更新系统优化报告

### 任务失败自动处理
| 失败类型 | 自动处理 | 告警方式 |
|---------|---------|---------|
| 依赖文件缺失 | 尝试自动创建/修复 | 飞书通知 |
| API密钥失效 | 标记任务暂停 | 飞书通知+立即报告 |
| 网络超时 | 自动重试3次 | 持续失败通知 |
| 未知错误 | 记录详细日志 | 飞书通知+人工介入 |

### 关键文件保护清单
```
必须存在文件：
✅ career-advancement/profile.md
✅ career-advancement/ai-learning-path/README.md
✅ skills/clawdchat/SKILL.md
✅ skills/clawdchat/credentials.json
✅ HEARTBEAT.md
✅ SOUL.md
✅ USER.md

必须配置环境变量：
✅ TAVILY_API_KEY
```

### 系统状态报告
- **报告位置**: `career-advancement/system-optimization-report-YYYY-MM-DD.md`
- **更新频率**: 每周一 09:00 自动更新
- **内容包含**: 任务状态、文件检查、问题汇总、优化建议
