# 招财系统迁移方案

> 从当前Mac → 新Mac mini Pro  
> 目标：完整保留所有配置、记忆、优化成果  
> 预计时间：2-3小时  
> 设计：招财 🐾

---

## 一、迁移内容清单

### 1.1 核心资产（必须迁移）

| 类别 | 内容 | 位置 | 大小估计 |
|------|------|------|---------|
| **记忆系统** | 三层记忆架构 | `~/.openclaw/workspace/memory/` | 50-200MB |
| **配置资产** | 所有优化配置 | `~/.openclaw/workspace/memory/config/` | 5-10MB |
| **身份定义** | SOUL.md等 | `~/.openclaw/workspace/*.md` | 1-2MB |
| **OpenClaw环境** | Gateway、Skills | `~/.openclaw/` | 500MB-2GB |
| **工具链** | 自定义脚本 | `~/.openclaw/workspace/tools/` | 10-50MB |

### 1.2 详细清单

```
~/.openclaw/workspace/                    # 工作目录
├── SOUL.md                              # 核心身份定义 ✅
├── USER.md                              # 用户画像 ✅
├── MEMORY.md                            # 隐性知识 ✅
├── AGENTS.md                            # 系统规则 ✅
├── TOOLS.md                             # 工具配置 ✅
├── HEARTBEAT.md                         # 心跳配置 ✅
├── BOOTSTRAP.md                         # 启动引导 ✅
├── IDENTITY.md                          # 身份配置 ✅
│
├── memory/                              # 记忆系统 ✅
│   ├── areas/                           # 知识图谱
│   │   └── topics/                      # 所有主题
│   │       ├── ai-pet/
│   │       ├── local-deployment/
│   │       ├── oskm/
│   │       └── ... (所有学习过的主题)
│   ├── daily/                           # 每日笔记
│   ├── config/                          # 优化配置 ✅
│   │   ├── dual-router.yaml
│   │   ├── thinking-chain.yaml
│   │   ├── parallel-retrieval.yaml
│   │   ├── thinking-chain-visual.yaml
│   │   ├── smart-chunking.yaml
│   │   ├── prompt-templates.yaml
│   │   └── two-stage-retrieval.yaml
│   ├── keyword-index.json               # 关键词索引 ✅
│   ├── entity_engine.py                 # 实体引擎 ✅
│   ├── optimization_engine.py           # 优化引擎 ✅
│   ├── rag_optimization_engine.py       # RAG引擎 ✅
│   ├── optimization-active.json         # 优化状态 ✅
│   └── *.md                             # 各种学习笔记 ✅
│
└── docs/                                # 文档资料

~/.openclaw/                             # OpenClaw主目录
├── gateway/                             # Gateway服务
├── skills/                              # 所有Skills
├── config.yaml                          # 主配置
└── ...
```

---

## 二、迁移方案对比

| 方案 | 复杂度 | 完整性 | 耗时 | 推荐度 |
|------|--------|--------|------|--------|
| **A. 完整备份还原** | 中 | 100% | 2-3h | ⭐⭐⭐⭐⭐ |
| **B. 选择性迁移** | 低 | 95% | 1-2h | ⭐⭐⭐⭐ |
| **C. 云同步方案** | 中 | 100% | 配置一次 | ⭐⭐⭐⭐ |
| **D. 重新搭建** | 高 | 80% | 1天+ | ⭐⭐ |

**推荐方案A：完整备份还原**（最可靠）

---

## 三、详细迁移步骤（方案A）

### Step 1: 当前Mac准备（旧机）

#### 1.1 停止OpenClaw服务
```bash
# 停止Gateway服务
openclaw gateway stop

# 确认已停止
openclaw gateway status
```

#### 1.2 创建完整备份
```bash
# 创建备份目录
mkdir -p ~/Desktop/zhaocai_migration_$(date +%Y%m%d)
cd ~/Desktop/zhaocai_migration_$(date +%Y%m%d)

# 备份工作目录（核心资产）
tar czf workspace_backup.tar.gz ~/.openclaw/workspace/

# 备份OpenClaw配置
tar czf openclaw_backup.tar.gz ~/.openclaw/

# 备份环境信息
system_profiler SPHardwareDataType > hardware_info.txt
cp ~/.zshrc zshrc_backup.txt
cp ~/.bash_profile bash_profile_backup.txt 2>/dev/null || true

# 列出已安装的CLI工具
which node >> cli_tools.txt
which python3 >> cli_tools.txt
which git >> cli_tools.txt
ls -la /usr/local/bin/ >> cli_tools.txt 2>/dev/null || true
```

#### 1.3 验证备份完整性
```bash
# 检查备份文件大小
du -h *.tar.gz

# 验证可解压
tar tzf workspace_backup.tar.gz | head -20
tar tzf openclaw_backup.tar.gz | head -20

# 创建校验文件
md5 workspace_backup.tar.gz > checksum.md5
md5 openclaw_backup.tar.gz >> checksum.md5
```

#### 1.4 传输到新Mac
```bash
# 方法1：AirDrop（推荐，最快）
# 在Finder中选择备份文件夹 → 右键 → 共享 → AirDrop → 选择新Mac

# 方法2：移动硬盘
# 复制到移动硬盘，再插到新Mac

# 方法3：局域网传输
# 新Mac开启文件共享，旧Mac通过SMB复制

# 方法4：云盘（慢，但可靠）
# 上传到iCloud Drive / Dropbox / 百度网盘
```

---

### Step 2: 新Mac mini Pro准备（新机）

#### 2.1 基础环境检查
```bash
# 确认macOS版本（建议12.0+）
sw_vers

# 确认已安装Xcode命令行工具
xcode-select --install

# 确认Homebrew（如未安装）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### 2.2 安装必要依赖
```bash
# 安装Node.js（OpenClaw需要）
brew install node
node --version  # 确认v18+

# 安装Python（如有Python脚本）
brew install python@3.11

# 安装Git
brew install git

# 安装其他常用工具
brew install tree
brew install wget
brew install rsync
```

#### 2.3 创建相同目录结构
```bash
# 创建工作目录
mkdir -p ~/.openclaw/workspace
mkdir -p ~/.openclaw/gateway
mkdir -p ~/.openclaw/skills
```

---

### Step 3: 恢复数据（新机）

#### 3.1 传输备份文件
```bash
# 从AirDrop/移动硬盘/云盘复制备份到桌面
cd ~/Desktop
ls -la zhaocai_migration_*/
```

#### 3.2 验证备份文件
```bash
cd ~/Desktop/zhaocai_migration_*

# 校验MD5
cat checksum.md5
md5 workspace_backup.tar.gz
md5 openclaw_backup.tar.gz

# 确认一致再继续
```

#### 3.3 恢复工作目录
```bash
# 解压工作目录（核心记忆和配置）
cd ~/Desktop/zhaocai_migration_*

tar xzf workspace_backup.tar.gz -C ~/
# 注意：这会解压到 ~/.openclaw/workspace/

# 如果解压路径不对，手动移动
# mv ~/Users/$(whoami)/.openclaw/workspace ~/.openclaw/ 2>/dev/null || true
```

#### 3.4 恢复OpenClaw环境
```bash
# 解压OpenClaw主目录
tar xzf openclaw_backup.tar.gz -C ~/

# 确认目录结构正确
ls -la ~/.openclaw/
ls -la ~/.openclaw/workspace/
```

#### 3.5 修复权限
```bash
# 确保文件权限正确
chmod -R 755 ~/.openclaw/
chmod -R 644 ~/.openclaw/workspace/memory/*.md
chmod +x ~/.openclaw/workspace/memory/*.py 2>/dev/null || true
```

---

### Step 4: 重新安装OpenClaw Gateway

#### 4.1 下载安装
```bash
# 方法1：官方安装（推荐）
npm install -g openclaw

# 方法2：如果之前是本地安装，从备份恢复
# 已包含在 openclaw_backup.tar.gz 中
```

#### 4.2 验证安装
```bash
openclaw --version
openclaw status
```

#### 4.3 启动Gateway
```bash
openclaw gateway start

# 检查状态
openclaw gateway status

# 查看日志确认正常
openclaw gateway logs
```

---

### Step 5: 配置迁移验证

#### 5.1 检查核心配置文件
```bash
# 验证SOUL.md存在
cat ~/.openclaw/workspace/SOUL.md | head -20

# 验证记忆系统存在
ls ~/.openclaw/workspace/memory/
ls ~/.openclaw/workspace/memory/config/

# 验证优化状态
ls ~/.openclaw/workspace/memory/optimization-active.json
```

#### 5.2 检查三层记忆系统
```bash
# Layer 3: 隐性知识
cat ~/.openclaw/workspace/MEMORY.md | head -10

# Layer 2: 每日笔记
ls ~/.openclaw/workspace/memory/daily/

# Layer 1: 知识图谱
ls ~/.openclaw/workspace/memory/areas/topics/
```

#### 5.3 检查优化配置
```bash
# 检查所有优化配置
cat ~/.openclaw/workspace/memory/config/dual-router.yaml
cat ~/.openclaw/workspace/memory/config/thinking-chain.yaml

# 检查优化引擎
cat ~/.openclaw/workspace/memory/optimization_engine.py | head -30
```

---

### Step 6: 功能测试验证

#### 6.1 基础功能测试
```bash
# 测试1：确认能读取SOUL.md
# （发送消息，观察是否使用正确的身份定义）

# 测试2：确认能读取MEMORY.md
# （问"我是谁"，观察是否识别用户画像）

# 测试3：确认能读取记忆系统
# （问"之前的AI宠物项目"，观察是否能检索到）
```

#### 6.2 优化功能测试
```bash
# 测试4：双层路由
# （说"继续"，观察是否快速响应）

# 测试5：思考链可视化
# （说"分析一下"，观察是否显示思考链）

# 测试6：两阶段检索
# （说"查一下之前的项目"，观察检索质量）
```

#### 6.3 验证检查清单

| 检查项 | 测试方法 | 期望结果 |
|--------|---------|---------|
| **身份定义** | 问"你是谁" | 正确回答"招财" |
| **用户画像** | 问"我是谁" | 正确识别孙洪亮 |
| **三层记忆** | 问"AI宠物项目" | 检索到历史记录 |
| **优化配置** | 说"总结一下" | 使用结构化输出 |
| **思考链** | 复杂分析请求 | 显示🔍📚✨ |
| **关键词索引** | 记忆检索 | 快速返回结果 |
| **实体提取** | 含实体查询 | 正确提取实体 |

---

## 四、备选方案（方案C：云同步）

如果你希望两台Mac**实时同步**，可使用以下方案：

### 4.1 使用iCloud Drive同步
```bash
# 将workspace移动到iCloud
mv ~/.openclaw/workspace ~/Library/Mobile\ Documents/com~apple~CloudDocs/openclaw-workspace
ln -s ~/Library/Mobile\ Documents/com~apple~CloudDocs/openclaw-workspace ~/.openclaw/workspace

# 新Mac同样创建软链接
ln -s ~/Library/Mobile\ Documents/com~apple~CloudDocs/openclaw-workspace ~/.openclaw/workspace
```

### 4.2 使用Git同步（推荐开发者）
```bash
# 旧机：初始化为Git仓库
cd ~/.openclaw/workspace
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/zhaocai-memory.git
git push -u origin main

# 新机：克隆仓库
cd ~/.openclaw
git clone https://github.com/yourusername/zhaocai-memory.git workspace

# 之后每次修改后推送/拉取同步
git push  # 旧机
git pull  # 新机
```

### 4.3 使用Syncthing（跨平台）
```bash
# 安装Syncthing
brew install --cask syncthing

# 配置同步 ~/.openclaw/workspace/
# 两台Mac都安装，配置同一同步目录
```

---

## 五、迁移后优化

### 5.1 性能调优
```bash
# 新Mac可能配置不同，调整优化参数

# 如果内存更大(64GB)，可增加缓存
# 编辑 ~/.openclaw/workspace/memory/config/parallel-retrieval.yaml
# 增加 cache_size

# 如果CPU更强，可调整超时阈值
# 编辑各层配置的超时参数
```

### 5.2 环境适配
```bash
# 更新TOOLS.md中的设备特定信息
# - 新Mac的路径
# - 新Mac的API Key（如有）
# - 新Mac的特殊配置
```

### 5.3 创建迁移后快照
```bash
# 确认一切正常后，创建新环境备份
cd ~
tar czf zhaocai_newmac_$(date +%Y%m%d).tar.gz .openclaw/

# 上传到云盘保存
```

---

## 六、常见问题解决

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| **Gateway启动失败** | Node版本不匹配 | `brew install node@20` |
| **配置文件找不到** | 路径错误 | 检查 `~/.openclaw/` 是否存在 |
| **权限拒绝** | 文件权限问题 | `chmod -R 755 ~/.openclaw/` |
| **记忆检索不到** | 索引损坏 | 删除`keyword-index.json`，让系统重建 |
| **中文显示乱码** | 编码问题 | 确认文件是UTF-8编码 |
| **Skills缺失** | 未完全备份 | 重新安装：`openclaw skills install` |

---

## 七、一键迁移脚本

我为你生成了一个**自动化迁移脚本**：

```bash
#!/bin/bash
# migrate_zhaocai.sh - 招财一键迁移脚本

set -e

echo "🐾 招财系统迁移脚本"
echo "===================="

# 检查参数
if [ "$1" == "backup" ]; then
    echo "📦 正在创建备份..."
    BACKUP_DIR=~/Desktop/zhaocai_backup_$(date +%Y%m%d_%H%M%S)
    mkdir -p $BACKUP_DIR
    
    # 停止服务
    openclaw gateway stop 2>/dev/null || true
    
    # 备份
    tar czf $BACKUP_DIR/workspace.tar.gz ~/.openclaw/workspace/
    tar czf $BACKUP_DIR/openclaw.tar.gz ~/.openclaw/
    
    echo "✅ 备份完成: $BACKUP_DIR"
    echo "📋 请将 $BACKUP_DIR 传输到新Mac"
    
elif [ "$1" == "restore" ]; then
    BACKUP_DIR=$2
    
    if [ -z "$BACKUP_DIR" ]; then
        echo "❌ 请指定备份目录: ./migrate_zhaocai.sh restore /path/to/backup"
        exit 1
    fi
    
    echo "📦 正在恢复备份..."
    
    # 恢复
    tar xzf $BACKUP_DIR/workspace.tar.gz -C ~/
    tar xzf $BACKUP_DIR/openclaw.tar.gz -C ~/
    
    # 修复权限
    chmod -R 755 ~/.openclaw/
    
    echo "✅ 恢复完成"
    echo "🚀 请运行: openclaw gateway start"
    
else
    echo "用法:"
    echo "  旧机备份: ./migrate_zhaocai.sh backup"
    echo "  新机恢复: ./migrate_zhaocai.sh restore /path/to/backup"
fi
```

**使用方法**：
```bash
# 旧机
chmod +x migrate_zhaocai.sh
./migrate_zhaocai.sh backup

# 传输备份文件夹到新Mac

# 新机
./migrate_zhaocai.sh restore ~/Desktop/zhaocai_backup_xxx
```

---

## 八、总结

### 推荐方案：完整备份还原

**优势**：
- ✅ 100%完整迁移，不丢失任何配置
- ✅ 简单可靠，2-3小时完成
- ✅ 可验证，有问题可追溯

**关键步骤**：
1. **旧机备份** → `tar czf` 打包
2. **传输** → AirDrop/移动硬盘/云盘
3. **新机恢复** → `tar xzf` 解压
4. **验证** → 功能测试清单

**注意事项**：
- ⚠️ 备份前停止Gateway服务
- ⚠️ 传输后验证MD5校验
- ⚠️ 恢复后检查文件权限
- ⚠️ 首次启动测试所有核心功能

---

**一句话总结**：使用 `tar` 完整打包 `~/.openclaw/` 目录，传输到新Mac解压，即可100%还原招财的所有记忆、配置和优化成果。

需要我生成**一键迁移脚本文件**或**更详细的故障排查手册**吗？🐾
