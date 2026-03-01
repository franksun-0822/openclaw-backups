---
name: migration-guide
description: >
  Complete migration solution for OpenClaw workspace to new Mac.
  Use when: migrating to new Mac, backing up system, restoring configuration.
  Requires: tar, Node.js, Python 3.10+
  Outputs: Complete restored system with all memories and configs
---

# 招财系统迁移指南

## Quick Migration (3 Steps)

### Step 1: Backup (Old Mac)
```bash
openclaw gateway stop
mkdir ~/Desktop/zhaocai_backup
tar czf ~/Desktop/zhaocai_backup/workspace.tar.gz ~/.openclaw/workspace/
tar czf ~/Desktop/zhaocai_backup/openclaw.tar.gz ~/.openclaw/
# AirDrop to new Mac
```

### Step 2: Restore (New Mac)
```bash
brew install node python3
tar xzf workspace.tar.gz -C ~/
tar xzf openclaw.tar.gz -C ~/
chmod -R 755 ~/.openclaw/
```

### Step 3: Verify
```bash
npm install -g openclaw
openclaw gateway start
# Test: Ask "我是谁" → should recognize user
```

## Migration Checklist

| Asset | Location | Size | Critical |
|-------|----------|------|----------|
| Memory System | `memory/` | 50-200MB | ⭐⭐⭐⭐⭐ |
| Configs | `memory/config/` | 5-10MB | ⭐⭐⭐⭐⭐ |
| Identity | `SOUL.md` etc. | 1-2MB | ⭐⭐⭐⭐⭐ |
| OpenClaw | `~/.openclaw/` | 500MB-2GB | ⭐⭐⭐ |

## What Gets Migrated

✅ Three-layer memory system (L1/L2/L3)  
✅ All optimization configs (dual-router, thinking-chain, etc.)  
✅ Identity definition (SOUL.md, USER.md, MEMORY.md)  
✅ Learning notes and knowledge graph  
✅ Keyword index and entity engine  
✅ Daily notes and optimization logs  

## Verification Tests

| Test | Command | Expected |
|------|---------|----------|
| Identity | "你是谁" | "我是招财" |
| User | "我是谁" | Recognize user |
| Memory | "AI宠物项目" | Retrieve history |
| Optimization | "总结一下" | Structured output |
| Thinking Chain | Complex analysis | Show 🔍📚✨ |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Gateway fails | `brew install node@20` |
| Config not found | Check `~/.openclaw/` exists |
| Permission denied | `chmod -R 755 ~/.openclaw/` |
| Memory missing | Rebuild index: delete `keyword-index.json` |

For detailed guide, see [REFERENCE.md](REFERENCE.md).
For one-click script, see [migrate.sh](migrate.sh).
