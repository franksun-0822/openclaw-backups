# OpenClaw 备份报告

**备份时间**: 2026-03-01 12-27-23  
**时区**: Asia/Shanghai  
**备份版本**: V2.0

---

## 📦 备份内容统计

| 项目 | 数量/大小 | 状态 |
|------|-----------|------|
| 对话Session |        3 个 | ✅ |
| 对话记录总大小 |  19M | ✅ |
| 记忆系统大小 | 856K | ✅ |
| 配置文件 | 5+ 个 | ✅ |

---

## 📁 备份目录结构

```
/Users/sunhongliang/.openclaw/workspace/backups/conversation-repo/
├── conversations/2026-03-01/     # 当日对话记录
│   ├── [session-id].jsonl
│   └── ...
├── memory/                     # 完整记忆系统
│   ├── daily/
│   └── areas/topics/
├── configs/2026-03-01/            # 配置文件
│   ├── HEARTBEAT.md
│   ├── MEMORY.md
│   └── ...
└── BACKUP_REPORT_2026-03-01.md    # 本报告
```

---

## 🔍 对话记录详情

- /Users/sunhongliang/.openclaw/workspace/backups/conversation-repo/conversations/2026-03-01/ac3e4fb2-bfd4-4ebc-aeab-3451e85eb469.jsonl: 2.0M
- /Users/sunhongliang/.openclaw/workspace/backups/conversation-repo/conversations/2026-03-01/e8e2e021-0416-450c-b6bc-cea3bdcbb231.jsonl: 3.0M
- /Users/sunhongliang/.openclaw/workspace/backups/conversation-repo/conversations/2026-03-01/ff86af4f-f445-4dfc-ba08-5abdf9b3b43d.jsonl: 47K

---

## 💡 恢复说明

如需恢复数据：

```bash
# 1. 克隆备份仓库
git clone https://github.com/franksun-0822/openclaw-conversation-backups.git

# 2. 恢复对话记录
cp -r conversations/2026-03-01/* ~/.openclaw/agents/main/sessions/

# 3. 恢复记忆系统
cp -r memory/* ~/.openclaw/workspace/memory/

# 4. 恢复配置
cp configs/2026-03-01/* ~/.openclaw/workspace/
```

---

*自动备份 by OpenClaw Backup System V2.0*
