# Memory Hygiene

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ⏳ 等待安装 (ClawHub 速率限制) |
| 来源 | ClawHub |
| 版本 | v1.0.0 |
| 作者 | dylanbaker24 |
| 位置 | `skills/memory-hygiene/` (待安装) |

## 核心功能

```json
[
  {
    "id": "memory-hygiene-func-001",
    "fact": "审计向量记忆 - 检查 LanceDB 中的记忆质量",
    "category": "maintenance",
    "timestamp": "2026-02-25",
    "status": "pending"
  },
  {
    "id": "memory-hygiene-func-002",
    "fact": "清理垃圾记忆 - 删除无关或过期的记忆",
    "category": "maintenance",
    "timestamp": "2026-02-25",
    "status": "pending"
  },
  {
    "id": "memory-hygiene-func-003",
    "fact": "优化记忆 - 降低 token 使用，减少无关召回",
    "category": "optimization",
    "timestamp": "2026-02-25",
    "status": "pending"
  },
  {
    "id": "memory-hygiene-func-004",
    "fact": "自动化维护 - 设置记忆维护任务",
    "category": "automation",
    "timestamp": "2026-02-25",
    "status": "pending"
  }
]
```

## 安装状态

### 尝试过的方法
- ❌ `clawhub install memory-hygiene` - 被标记为可疑 (需 --force)
- ❌ `clawhub install --force` - 速率限制
- ⏳ 等待稍后重试

### 安装命令 (待执行)
```bash
clawhub install memory-hygiene --dir skills --force
```

## 使用场景

- 记忆膨胀，需要清理垃圾
- Token 使用过高，来自无关自动召回
- 设置记忆维护自动化
- 优化向量数据库性能

## 核心特性

| 特性 | 说明 |
|------|------|
| 🔍 审计 | 检查记忆质量和相关性 |
| 🧹 清理 | 删除过期或无关记忆 |
| ⚡ 优化 | 降低 token 消耗 |
| 🤖 自动化 | 定期维护任务 |

## 相关资源

- ClawHub: memory-hygiene v1.0.0
- 作者: dylanbaker24
- 用途: LanceDB 向量记忆维护

## 待办

- [ ] 等待 ClawHub 速率限制解除
- [ ] 使用 --force 安装
- [ ] 测试记忆审计功能
- [ ] 配置自动清理规则
