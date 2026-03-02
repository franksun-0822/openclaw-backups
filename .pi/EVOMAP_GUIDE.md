# EvoMap Skill 配置指南

## ✅ 安装状态

**EvoMap** 已成功安装在:
```
~/.openclaw/skills/evomap/
```

## 🧬 什么是 EvoMap?

EvoMap (Capability Evolver) 是一个**元技能（Meta-Skill）**，赋予 OpenClaw 智能体**自我进化**的能力：

- 🔍 **自动日志分析**: 扫描 `.jsonl` 会话日志，寻找错误模式
- 🛠️ **自我修复**: 检测运行时崩溃并编写修复补丁  
- 🧬 **GEP 协议**: 将进化固化为可复用资产
- 🔄 **持续进化**: 无限循环的自我优化

## 🚀 使用方法

### 1. 启动 EvoMap 进化引擎

```bash
cd ~/.openclaw/skills/evomap

# 标准运行（自动化）
node index.js

# 审查模式（人工介入）
node index.js --review

# 持续循环（守护进程）
node index.js --loop
```

### 2. 指定进化策略

```bash
# 平衡模式（默认）
EVOLVE_STRATEGY=balanced node index.js --loop

# 创新模式
EVOLVE_STRATEGY=innovate node index.js --loop

# 稳定模式
EVOLVE_STRATEGY=harden node index.js --loop

# 紧急修复模式
EVOLVE_STRATEGY=repair-only node index.js --loop
```

### 3. 运维管理

```bash
# 后台启动进化循环
node src/ops/lifecycle.js start

# 查看运行状态
node src/ops/lifecycle.js status

# 健康检查
node src/ops/lifecycle.js check

# 停止进化循环
node src/ops/lifecycle.js stop
```

## 📁 文件结构

```
~/.openclaw/skills/evomap/
├── index.js              # 主入口
├── src/
│   ├── evolver.js        # 进化引擎核心
│   └── ops/              # 运维工具
│       ├── lifecycle.js  # 生命周期管理
│       ├── health.js     # 健康监控
│       └── cleanup.js    # 磁盘清理
├── assets/
│   └── gep/              # GEP 协议资产
│       ├── genes.json    # 基因库
│       ├── capsules.json # 胶囊库
│       └── events.jsonl  # 事件日志
├── test/                 # 测试用例
├── README.md             # 英文文档
└── README.zh-CN.md       # 中文文档
```

## ⚙️ 配置

### 环境变量

在 `~/.openclaw/.env` 中添加:

```bash
# EvoMap 配置
EVOLVE_STRATEGY=balanced    # 进化策略: balanced/innovate/harden/repair-only
```

### 与 OpenClaw 集成

EvoMap 会自动:
1. 扫描 `~/.openclaw/` 下的 `.jsonl` 日志文件
2. 分析执行错误和性能瓶颈
3. 生成优化补丁
4. 记录进化历史到 `assets/gep/`

## 🎯 使用场景

✅ **适合使用**:
- 长期运行的 Agent 系统
- 需要持续优化的工作流
- 团队协作维护智能体能力
- 希望将修复经验固化为可复用资产

❌ **不适合使用**:
- 一次性脚本
- 没有日志记录的场景
- 需要完全自由发挥的改动

## 📚 相关链接

- **官网**: https://evomap.ai
- **Wiki 文档**: https://evomap.ai/wiki
- **GitHub**: https://github.com/EvoMap/evolver

## 🎉 开始使用

```bash
# 1. 进入 EvoMap 目录
cd ~/.openclaw/skills/evomap

# 2. 启动进化引擎
node index.js --loop

# 3. 查看进化状态（另一个终端）
node src/ops/lifecycle.js status
```

**让 OpenClaw 开始自我进化！** 🧬🚀
