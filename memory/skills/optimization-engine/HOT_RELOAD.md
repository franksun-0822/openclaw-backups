# 热更新机制 (Hot Reload)

> 配置修改后无需重启，自动重新加载  
> 零停机更新，持续优化

---

## 两种热更新模式

### 模式1：手动重载（推荐用于测试）

```python
from optimization_engine import OptimizationEngine

# 初始引擎
engine = OptimizationEngine()

# 修改配置文件...

# 重新创建实例，自动加载最新配置
engine = OptimizationEngine()  # ✅ 已更新
```

**特点**：
- 简单可靠
- 适合开发测试
- 旧实例自动释放

### 模式2：自动监听（生产环境）

```python
from hot_reload import start_hot_reload
from optimization_engine import OptimizationEngine

# 启动文件监听
start_hot_reload(
    engine_class=OptimizationEngine,
    config_dir="~/.openclaw/workspace/memory/config"
)
```

**特点**：
- 文件修改自动检测
- 2秒冷却期（避免频繁重载）
- 适合生产环境

---

## 热更新范围

| 配置文件 | 热更新支持 | 说明 |
|---------|-----------|------|
| `dual-router.yaml` | ✅ 支持 | 路由规则立即生效 |
| `thinking-chain.yaml` | ✅ 支持 | 思考链配置更新 |
| `smart-chunking.yaml` | ✅ 支持 | 切分策略更新 |
| `prompt-templates.yaml` | ✅ 支持 | 模板内容更新 |
| Python代码 | ❌ 不支持 | 需要重启 |

---

## 使用示例

### 测试热更新

```bash
cd ~/.openclaw/workspace/memory/skills/optimization-engine/scripts

# 方法1：手动测试
python hot_reload.py manual

# 方法2：自动监听（需要watchdog）
pip install watchdog
python hot_reload.py
```

### 修改配置并观察

```bash
# 1. 启动监听
python hot_reload.py

# 2. 在另一个终端修改配置
echo "test_pattern: keywords: ['test123']" >> \
  ~/.openclaw/workspace/memory/config/dual-router.yaml

# 3. 观察输出
# 🔄 配置文件修改: .../dual-router.yaml
#    重新加载引擎...
#    ✅ 重载成功
```

---

## 架构设计

```
配置文件
    ↓ (修改)
FileSystemEventHandler
    ↓ (检测)
ConfigReloader
    ↓ (冷却期检查)
重新创建Engine实例
    ↓ (自动加载)
新配置生效
```

---

## 安全机制

| 机制 | 说明 |
|------|------|
| **冷却期** | 2秒内多次修改只触发一次重载 |
| **异常捕获** | 配置错误不中断服务，保留旧配置 |
| **文件过滤** | 只监听.yaml文件 |
| **实例隔离** | 新实例创建后旧实例自动释放 |

---

## 性能影响

| 指标 | 数值 | 说明 |
|------|------|------|
| 重载时间 | <100ms | 创建新实例 |
| 冷却期 | 2s | 防止频繁重载 |
| 内存影响 | 瞬时双倍 | 旧实例等待GC |
| 服务中断 | 0ms | 无缝切换 |

---

## 最佳实践

### 开发环境
```bash
# 启动自动监听
python hot_reload.py

# 自由修改配置，自动生效
```

### 生产环境
```python
# 蓝绿部署策略
# 1. 修改配置
# 2. 手动触发重载
# 3. 验证新配置
# 4. 回滚能力（保留旧配置备份）
```

### 配置版本管理
```bash
# 修改前备份
cp dual-router.yaml dual-router.yaml.bak.$(date +%Y%m%d)

# 修改配置
vim dual-router.yaml

# 验证
python test_routing.py

# 如失败，快速回滚
cp dual-router.yaml.bak.20260227 dual-router.yaml
```

---

## 故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| 修改未生效 | 冷却期内多次修改 | 等待2秒后再次修改 |
| 重载失败 | 配置格式错误 | 检查YAML语法 |
| 内存增长 | 旧实例未释放 | 正常，等待GC |
| 监听不启动 | watchdog未安装 | `pip install watchdog` |

---

**热更新机制完成** 🐾
