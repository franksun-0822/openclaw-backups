# OpenClaw Skill Manager (oskm)

**统一多 Agent Skills 管理工具**

受 [@empjs/skill](https://skill.empjs.dev) 架构启发，专为 OpenClaw 生态设计的多 Agent Skills 统一管理方案。

---

## 🎯 核心特性

### 1. 统一存储架构
- 所有技能集中存储在 `~/.openclaw/skills/`
- 各 Agent 通过符号链接共享同一套技能
- 零拷贝，即时同步

### 2. 智能 Agent 检测
自动检测系统中已安装的 AI Agent：
- ✅ Claude Code
- ✅ Cursor
- ✅ OpenCode
- ✅ Windsurf
- ✅ Cline / Roo Code
- ✅ GitHub Copilot
- ✅ Continue
- ✅ Codex CLI
- ✅ Gemini Code
- ✅ Trae
- ✅ OpenClaw

### 3. 多源安装支持
```bash
# GitHub 仓库
oskm install https://github.com/user/repo/tree/main/skills/my-skill

# Git 仓库
oskm install https://github.com/user/repo.git

# NPM 包
oskm install @scope/skill-name

# 本地目录（开发模式）
oskm install ./my-skill --link
```

### 4. 开发者友好
```bash
# 开发模式 - 修改立即同步到所有 Agent
oskm install ./my-skill --link
```

---

## 📦 安装

### 方式一：全局安装（推荐）

```bash
# 克隆仓库
git clone https://github.com/openclaw/oskm.git
cd oskm

# 创建软链接到系统 PATH
ln -sf $(pwd)/oskm.js /usr/local/bin/oskm

# 验证安装
oskm version
```

### 方式二：本地安装

```bash
# 添加到 PATH
echo 'export PATH="$HOME/.openclaw/workspace/tools/oskm:$PATH"' >> ~/.zshrc

# 重新加载配置
source ~/.zshrc
```

---

## 🚀 快速开始

### 1. 初始化

```bash
oskm init
```

这将创建：
- `~/.openclaw/skills/` - 统一技能存储目录
- `~/.openclaw/config/oskm.json` - 配置文件

### 2. 检测 Agent

```bash
oskm agents
```

输出示例：
```
🔍 检测系统中已安装的 AI Agent...
  ✓ 已安装 Claude Code
  ✓ 已安装 Cursor [已链接]
  ○ 未安装 OpenCode
  ✓ 已安装 Windsurf
  ...

检测到 3 个已安装的 Agent
```

### 3. 链接 Agent

```bash
# 链接所有已安装的 Agent
oskm link-all

# 或单独链接指定 Agent
oskm link claude-code
oskm link cursor
oskm link openclaw
```

### 4. 安装技能

```bash
# 从 GitHub 安装
oskm install https://github.com/anthropics/skills/tree/main/skills/skill-creator

# 本地开发模式
oskm install ./my-skill --link
```

### 5. 管理技能

```bash
# 列出已安装技能
oskm list

# 查看技能详情
oskm show skill-creator

# 更新技能
oskm update skill-creator

# 卸载技能
oskm uninstall skill-creator
```

---

## 📋 命令参考

| 命令 | 说明 |
|------|------|
| `oskm init` | 初始化配置 |
| `oskm agents` | 检测已安装的 Agent |
| `oskm link <agent>` | 链接指定 Agent |
| `oskm unlink <agent>` | 取消链接 |
| `oskm link-all` | 链接所有 Agent |
| `oskm install <source>` | 安装技能 |
| `oskm uninstall <name>` | 卸载技能 |
| `oskm update <name>` | 更新技能 |
| `oskm list` | 列出技能 |
| `oskm show <name>` | 显示详情 |
| `oskm search <keyword>` | 搜索技能 |
| `oskm clean` | 清理缓存 |

### Install 选项

```bash
oskm install <source> [options]

Options:
  --link, -l      开发模式（创建符号链接）
  --force, -f     强制覆盖已存在的技能
```

---

## 🏗️ 架构设计

```
┌─────────────────────────────────────────────────────────┐
│                    统一技能仓库                           │
│              ~/.openclaw/skills/                         │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐        │
│  │ skill-creator│ │ web-search  │ │ code-review │        │
│  └─────────────┘ └─────────────┘ └─────────────┘        │
└─────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
            ▼               ▼               ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│  Claude Code  │ │    Cursor     │ │   OpenClaw    │
│ ~/.claude/    │ │ ~/.cursor/    │ │ ~/.openclaw/  │
│   skills/ ────┘ │   skills/ ────┘ │  workspace/   │
│     ↓ symlink │     ↓ symlink │   skills/ ────┘
└───────────────┘ └───────────────┘     ↓ symlink
                                        └───────────────┘
```

### 核心技术

- **符号链接（Symlink）**：零拷贝，即时同步
- **统一存储**：单点管理，全局生效
- **智能检测**：自动识别系统中已安装的 Agent

---

## 🛠️ Skill 开发指南

### Skill 目录结构

```
my-skill/
├── SKILL.md          # 必需：技能描述和使用说明
├── package.json      # 可选：NPM 包配置
├── README.md         # 可选：详细文档
└── ...               # 其他资源文件
```

### SKILL.md 规范

```markdown
<name>Skill 名称</name>
<description>简短描述技能功能</description>
<version>1.0.0</version>
<author>作者名</author>

# Skill 名称

详细的使用说明...
```

### 开发流程

```bash
# 1. 创建技能目录
mkdir my-skill
cd my-skill

# 2. 创建 SKILL.md
cat > SKILL.md << 'EOF'
<name>My Skill</name>
<description>我的自定义技能</description>
<version>1.0.0</version>
<author>Your Name</author>

# My Skill

使用说明...
EOF

# 3. 开发模式安装
oskm install . --link

# 4. 修改 SKILL.md，立即同步到所有 Agent

# 5. 完成后发布（可选）
git push origin main
oskm install https://github.com/your/repo/tree/main/my-skill
```

---

## 🔄 与传统方式对比

| 特性 | 传统方式 | oskm |
|------|---------|------|
| 安装步骤 | 每个 Agent 单独安装 | 一次安装，全平台可用 |
| 存储空间 | 每个 Agent 一份副本 | 统一存储，节省空间 |
| 更新效率 | 需要逐个更新 | 一次更新，全部生效 |
| 开发体验 | 打包→安装→测试循环 | 链接模式，即时生效 |
| 管理复杂度 | 高（多个目录） | 低（统一管理） |
| 学习成本 | 需要了解每个 Agent 的技能系统 | 只需要了解 oskm |

---

## 🤝 兼容性

### 支持的 Agent 版本

- Claude Code: >= 0.2.0
- Cursor: >= 0.45.0
- OpenCode: >= 0.3.0
- Windsurf: >= 1.0.0
- 其他: 最新版本

### 操作系统

- ✅ macOS (Darwin)
- ✅ Linux
- ⚠️ Windows (需要 WSL)

---

## 📝 配置

配置文件位置：`~/.openclaw/config/oskm.json`

```json
{
  "version": "1.0.0",
  "defaultAgent": "openclaw",
  "autoLink": true,
  "mirrors": {
    "npm": "https://registry.npmmirror.com",
    "github": "https://ghproxy.com"
  }
}
```

---

## 🐛 故障排除

### 问题：符号链接创建失败

```bash
# 检查权限
ls -la ~/.claude/

# 手动删除原 skills 目录后重试
rm -rf ~/.claude/skills
oskm link claude-code
```

### 问题：Agent 检测不到

```bash
# 检查 Agent 安装位置
which claude
which cursor

# 手动指定路径（高级）
# 编辑 ~/.openclaw/config/agents.json
```

### 问题：技能安装失败

```bash
# 清理缓存
oskm clean

# 强制重新安装
oskm install <source> --force
```

---

## 🗺️ 路线图

- [ ] 技能市场集成（搜索、评分、推荐）
- [ ] 版本管理（技能版本控制和回滚）
- [ ] 团队协作（技能共享和权限管理）
- [ ] 使用统计（技能使用情况分析）
- [ ] GUI 界面（图形化管理工具）

---

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE)

---

## 🙏 致谢

- 架构灵感来自 [@empjs/skill](https://skill.empjs.dev)
- 为 OpenClaw 生态定制开发

---

**用 oskm，一次安装，处处可用！** 🚀