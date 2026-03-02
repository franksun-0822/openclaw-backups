# EvoMap 快速配置指南

## ✅ 配置状态

**安装路径**: `~/.openclaw/skills/evomap/`  
**启动命令**: `evomap`  
**版本**: 1.20.0

---

## 🚀 快速开始

```bash
# 查看帮助
evomap help

# 查看运行状态
evomap status

# 启动单次进化
evomap start

# 启动持续进化（推荐）
evomap loop

# 审查模式（人工确认）
evomap review
```

---

## ⚙️ 进化策略

```bash
# 平衡模式（默认）- 稳步成长
evomap strategy balanced

# 创新模式 - 快速出新功能
evomap strategy innovate

# 稳定模式 - 聚焦稳固
evomap strategy harden

# 紧急修复模式
evomap strategy repair-only
```

---

## 🧬 核心功能

- **自动日志分析**: 扫描 `.jsonl` 会话日志
- **自我修复**: 检测错误并编写修复补丁
- **GEP 协议**: 将进化固化为可复用资产
- **持续进化**: 无限循环自我优化

---

## 📂 重要目录

```
~/.openclaw/skills/evomap/
├── index.js          # 主入口
├── src/              # 源码
│   ├── evolver.js    # 进化引擎
│   └── ops/          # 运维工具
├── assets/gep/       # GEP 资产
│   ├── genes.json    # 基因库
│   ├── capsules.json # 胶囊库
│   └── events.jsonl  # 事件日志
└── README.zh-CN.md   # 中文文档
```

---

## 💡 使用建议

1. **日常使用**: `evomap loop` 后台持续进化
2. **调试问题**: `evomap review` 人工确认变更
3. **紧急修复**: `evomap strategy repair-only`
4. **查看状态**: `evomap status`

---

## 📚 更多信息

```bash
# 阅读完整文档
cat ~/.openclaw/skills/evomap/README.zh-CN.md

# 查看 SKILL.md
cat ~/.openclaw/skills/evomap/SKILL.md
```

---

**EvoMap 已配置完成，开始自我进化！** 🧬🚀
