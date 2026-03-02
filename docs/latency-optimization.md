# 对话回复延迟优化方案

## 🔍 延迟问题诊断

### 当前状态
- **Gateway延迟**: ~25ms (正常)
- **Gateway服务**: LaunchAgent未加载 (可能问题)
- **历史优化成果**: 已从1800ms降至900ms

### 常见延迟来源

| 来源 | 延迟 | 优化空间 |
|------|------|----------|
| Gateway启动 | 100-500ms | ✅ 预启动 |
| 工具加载 | 200-800ms | ✅ 缓存 |
| 记忆检索 | 100-300ms | ✅ 优化 |
| 模型响应 | 500-2000ms | ⚠️ 网络/服务商 |
| 消息回传 | 50-200ms | ✅ 通道优化 |

---

## 🚀 优化方案

### 方案1: 预启动 Gateway 服务

**问题**: Gateway LaunchAgent 未加载，每次需冷启动

**解决**:
```bash
# 检查当前状态
launchctl list | grep openclaw

# 如果未加载，手动启动
launchctl load ~/Library/LaunchAgents/ai.openclaw.gateway.plist

# 或重启Gateway
openclaw gateway restart
```

### 方案2: 启用工具缓存

**优化**: 避免重复加载技能定义

```bash
# 在 openclaw.json 中添加
{
  "tools": {
    "cache": {
      "enabled": true,
      "ttl": 3600
    }
  }
}
```

### 方案3: 优化记忆检索

**问题**: memory_search 可能耗时

**解决**:
- 限制搜索范围
- 使用更精确的查询
- 缓存常用记忆

```javascript
// 优化后的记忆检索
const recentMemories = await memory_search({
  query: context,
  maxResults: 5,  // 限制结果数
  days: 7         // 只查最近7天
});
```

### 方案4: 飞书通道优化

**针对当前飞书渠道**:

```yaml
# 在配置中添加
channels:
  feishu:
    timeout: 5000          # 5秒超时
    retry: 2               # 重试2次
    fast_ack: true         # 快速确认
```

### 方案5: 模型响应优化

**减少模型思考时间**:
```javascript
// 使用更轻量的模型进行简单任务
{
  "models": {
    "fast": "kimi-chat",      // 轻量模型
    "coding": "kimi-coding/k2p5"  // 复杂任务
  }
}
```

---

## 🛠️ 立即执行

### 步骤1: 启动 Gateway 服务
```bash
# 检查并启动
openclaw gateway status
openclaw gateway start

# 设置为开机启动
openclaw gateway install
```

### 步骤2: 更新配置文件
```bash
# 添加优化配置
cat >> ~/.openclaw/openclaw.json << 'EOF'
,
  "performance": {
    "toolCache": true,
    "memoryCache": true,
    "fastChannel": true
  }
EOF
```

### 步骤3: 重启 OpenClaw
```bash
openclaw restart
```

---

## 📊 优化效果预期

| 优化项 | 当前延迟 | 优化后 | 提升 |
|--------|---------|--------|------|
| Gateway启动 | 500ms | 50ms | 10x |
| 工具加载 | 300ms | 50ms | 6x |
| 记忆检索 | 200ms | 100ms | 2x |
| **总延迟** | **~1000ms** | **~200ms** | **5x** |

---

## ✅ 检查清单

- [ ] Gateway 服务已启动
- [ ] 工具缓存已启用
- [ ] 记忆检索已优化
- [ ] 飞书通道已调优
- [ ] 配置文件已更新
- [ ] OpenClaw 已重启

---

*优化方案基于之前 oskm-gateway 优化经验*
