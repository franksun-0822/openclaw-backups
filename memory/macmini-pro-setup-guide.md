# Mac mini Pro 配置清单与迁移方案

> 方案制定：招财 🐾  
> 适用场景：AI开发、本地大模型、多Agent系统  
> 预算范围：¥15,000-18,000

---

## 一、核心配置清单

### 1. Mac mini Pro 本体

| 配置项 | 推荐规格 | 价格 | 说明 |
|--------|----------|------|------|
| **芯片** | Apple M2 Pro (12核CPU + 19核GPU) | - | AI推理性价比最优 |
| **内存** | **32GB 统一内存** | - | 运行7B/13B模型必需 |
| **存储** | 512GB SSD | - | 系统+应用，数据放外置 |
| **网络** | 万兆以太网口 | - | 远程连接更稳定 |
| **总价** | - | **¥12,999** | 教育优惠可省¥800 |

**为什么不选M2 Max？**
- Max比Pro贵¥6,000，但AI推理提升有限
- 32GB内存相同，Max的38核GPU对LLM帮助不大
- 省下的钱可以升级外设

---

### 2. 显示器

| 选项 | 型号/规格 | 价格 | 推荐度 |
|------|-----------|------|--------|
| **性价比** | Redmi 27寸 4K (RMMNT27NU) | ¥1,599 | ⭐⭐⭐⭐⭐ |
| **中端** | Dell U2723QX 27寸 4K | ¥2,999 | ⭐⭐⭐⭐ |
| **高端** | Studio Display 27寸 5K | ¥11,499 | ⭐⭐⭐ |
| **双屏** | 2× Redmi 27寸 4K | ¥3,198 | ⭐⭐⭐⭐ |

**推荐：Redmi 27寸 4K**
- 理由：¥1,599性价比高，4K分辨率适合代码编写
- 接口：Type-C一线连（供电+视频+数据）
- 备选：如果预算充裕，Dell U2723QX色彩更好

---

### 3. 输入设备

| 类型 | 推荐型号 | 价格 | 说明 |
|------|----------|------|------|
| **键盘** | Keychron K3 Pro (矮轴机械) | ¥498 | 适配Mac，蓝牙/有线双模 |
| **鼠标** | Logitech MX Master 3S | ¥699 | 多设备切换，手势操作 |
| **触控板** | Apple Magic Trackpad | ¥899 | Mac手势体验最佳 |
| **合计** | - | **¥1,197-2,096** | 键盘+鼠标组合 |

**推荐组合**：Keychron K3 Pro + MX Master 3S
- 理由：K3 Pro矮轴适合长时间编码，MX Master手势提高效率
- 备选：如果习惯触控板，可以只买Magic Trackpad

---

### 4. 存储扩展

| 方案 | 容量 | 价格 | 速度 | 推荐度 |
|------|------|------|------|--------|
| **方案A** | 2TB NVMe SSD + 硬盘盒 | ¥800 | 1,000MB/s | ⭐⭐⭐⭐⭐ |
| **方案B** | 4TB NVMe SSD + 硬盘盒 | ¥1,500 | 1,000MB/s | ⭐⭐⭐⭐ |
| **方案C** | 2TB 品牌移动SSD | ¥1,200 | 500MB/s | ⭐⭐⭐ |

**推荐：方案A（2TB自组）**
- SSD：致态 TiPlus7100 2TB (¥650)
- 硬盘盒：绿联 USB4/雷电3 (¥150)
- 优势：比品牌SSD便宜¥400，速度更快

**数据规划**：
```
Mac mini 512GB (内置)
├── 系统：macOS + 应用 (100GB)
├── 用户数据：文档/下载 (100GB)
└── 预留：虚拟内存/缓存 (300GB)

外置 2TB SSD
├── AI模型 (Ollama): 100GB
├── 向量数据库: 50GB
├── 知识图谱数据: 200GB
├── 项目代码: 100GB
├── 备份/归档: 500GB
└── 预留增长空间: 1TB
```

---

### 5. 网络与连接

| 配件 | 规格 | 价格 | 说明 |
|------|------|------|------|
| **扩展坞** | 贝尔金 6合1 Type-C | ¥399 | 额外USB-A/HDMI/网口 |
| **网线** | 六类网线 2米 | ¥30 | 万兆口连接路由器 |
| **UPS** | APC BK650M2 (650VA) | ¥499 | 断电保护，数据安全 |

**UPS建议**：AI训练任务可能运行数小时，断电保护很重要。

---

## 二、总预算表

### 基础配置（¥15,000）

| 项目 | 型号 | 价格 |
|------|------|------|
| Mac mini Pro (M2 Pro 32GB/512GB) | 官方标配 | ¥12,999 |
| 显示器 | Redmi 27寸 4K | ¥1,599 |
| 键盘 | Keychron K3 Pro | ¥498 |
| 鼠标 | MX Master 3S | ¥699 |
| 外置存储 | 2TB NVMe自组 | ¥800 |
| **合计** | - | **¥16,595** |

### 高配版（¥18,000）

| 项目 | 升级 | 额外价格 |
|------|------|----------|
| 显示器 | Dell U2723QX | +¥1,400 |
| 外置存储 | 4TB NVMe | +¥700 |
| 触控板 | Magic Trackpad | +¥899 |
| UPS | APC BK650M2 | +¥499 |
| **合计** | - | **¥18,000+** |

---

## 三、分阶段迁移方案

### Phase 1: 采购与准备（1-2周）

**Week 1: 下单采购**
- [ ] Day 1-2: 比价下单（京东/天猫/拼多多百亿补贴）
- [ ] Day 3-5: 等待收货
- [ ] Day 6-7: 验货、开箱检查

**Week 2: 环境搭建**
- [ ] 连接显示器、键鼠
- [ ] 组装外置SSD
- [ ] 安装macOS、系统更新
- [ ] 基础配置（iCloud、Apple ID）

---

### Phase 2: 数据迁移（1周）

**Day 1-2: 应用安装**
```bash
# 安装 Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装开发工具
brew install git node python@3.11

# 安装AI工具
brew install --cask ollama
brew install --cask docker

# 安装效率工具
brew install --cask raycast
brew install --cask alfred
```

**Day 3-4: OpenClaw迁移**
```bash
# 1. MacBook Air上打包配置
cd ~/.openclaw/workspace
tar czf openclaw-backup-$(date +%Y%m%d).tar.gz .

# 2. 复制到Mac mini（AirDrop/移动硬盘）
# 3. Mac mini上解压
cd ~/.openclaw/workspace
tar xzf openclaw-backup-*.tar.gz

# 4. 重新安装依赖
openclaw gateway install
```

**Day 5: 记忆系统迁移**
```bash
# 同步记忆文件
rsync -av ~/memory/ user@mac-mini:~/memory/

# 同步配置
rsync -av ~/.openclaw/ user@mac-mini:~/.openclaw/
```

**Day 6-7: 功能验证**
- [ ] OpenClaw网关启动正常
- [ ] 记忆系统加载正常
- [ ] 优化引擎运行正常
- [ ] 飞书消息收发正常

---

### Phase 3: AI环境部署（1周）

**Day 1: Ollama部署**
```bash
# 安装Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 下载模型（外置SSD）
export OLLAMA_MODELS=/Volumes/SSD/ollama-models
ollama pull qwen2.5:7b
ollama pull qwen2.5:14b  # 可选

# 启动服务
ollama serve
```

**Day 2: 向量数据库**
```bash
# 安装Chroma（轻量级）
pip install chromadb

# 或安装Milvus（高性能，需Docker）
docker run -d --name milvus -p 19530:19530 milvusdb/milvus:latest
```

**Day 3: 语义检索测试**
```python
# 测试嵌入模型
from langchain.embeddings import OllamaEmbeddings

embeddings = OllamaEmbeddings(model="qwen2.5:7b")
text = "AI宠物项目"
vector = embeddings.embed_query(text)
print(f"Vector dimension: {len(vector)}")
```

**Day 4-5: 性能调优**
- [ ] 监控内存使用（活动监视器）
- [ ] 测试多模型并发
- [ ] 调整swap大小
- [ ] 优化Ollama参数

**Day 6-7: 压力测试**
- [ ] 运行Ollama 7B模型24小时
- [ ] 监控温度和降频情况
- [ ] 验证长时间稳定性

---

### Phase 4: 双机协作配置（持续优化）

**远程访问设置**
```bash
# Mac mini上启用SSH
sudo systemsetup -setremotelogin on

# 配置固定IP（路由器DHCP绑定）
# 或使用Tailscale异地组网
brew install --cask tailscale
```

**文件同步方案**
```bash
# 方案A: iCloud同步（简单）
# 方案B: Syncthing（快速、本地）
brew install --cask syncthing

# 方案C: Git + 私有仓库（代码/配置）
```

**工作流设计**
```
Mac mini Pro (主力)
├── AI模型推理
├── 向量检索
├── 长时间任务
└── 大容量数据

MacBook Air (便携)
├── 快速响应
├── 外出办公
├── 会议记录
└── 远程连接mini执行任务
```

---

## 四、实施时间表

| 周次 | 任务 | 里程碑 |
|------|------|--------|
| **Week 1** | 采购、收货 | 硬件到位 |
| **Week 2** | 环境搭建、基础配置 | 系统可用 |
| **Week 3** | 数据迁移、OpenClaw迁移 | 服务恢复 |
| **Week 4** | AI环境部署、测试 | 完整可用 |
| **Week 5+** | 双机协作优化、日常调优 | 效率最优 |

---

## 五、风险与应对

| 风险 | 概率 | 应对方案 |
|------|------|----------|
| 外置SSD速度不够 | 中 | 选USB4硬盘盒，实测速度 |
| 内存32GB仍不足 | 低 | 先测试Ollama 7B，再决定 |
| 网络连接不稳定 | 低 | 有线连接 + Tailscale备用 |
| 迁移过程数据丢失 | 低 | 多重备份：Time Machine + 云端 |
| 功耗/发热过高 | 低 | Mac mini散热好，监控温度 |

---

## 六、采购建议

### 最佳购买渠道

| 渠道 | 优势 | 建议 |
|------|------|------|
| **苹果官网** | 教育优惠、分期免息 | Mac mini本体 |
| **京东自营** | 售后好、物流快 | 显示器、外设 |
| **拼多多百亿补贴** | 价格最低 | 内存、SSD（选品牌店） |
| **天猫旗舰店** | 正品保障 | 键盘、鼠标 |

### 省钱技巧
1. **教育优惠**：学生/教师身份省¥800
2. **以旧换新**：MacBook Air抵扣¥3,000-5,000
3. **等促销**：618/双11价格更低
4. **自组SSD**：比买品牌省¥400

---

## 七、立即行动清单

### 今天可以做
- [ ] 确认配置清单
- [ ] 检查教育优惠资格
- [ ] 备份当前MacBook Air数据

### 本周完成
- [ ] 下单Mac mini Pro
- [ ] 下单显示器、外设
- [ ] 清理MacBook存储（准备迁移）

### 收到设备后
- [ ] 按Phase 1-4执行迁移
- [ ] 测试AI环境
- [ ] 优化双机协作流程

---

**一句话总结**：¥16,595配置清单，5周迁移计划，M2 Pro 32GB + 外置2TB SSD，性价比最高的AI开发工作站。

需要我帮你细化某个环节，或者制定应急预案吗？🐾
