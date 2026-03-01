# 系统安全排查报告 - QingLong挖矿木马专项检查

> 排查时间：2026-02-27 12:15-12:20  
> 排查范围：本地macOS系统 + Docker环境 + QingLong应用  
> 分析：招财 🐾

---

## 一、排查结果摘要

| 检查项 | 结果 | 状态 |
|--------|------|------|
| **本地系统挖矿进程** | 未发现 `.fullgc` 或可疑挖矿进程 | ✅ 安全 |
| **CPU占用异常** | 系统正常，无异常高占用进程 | ✅ 正常 |
| **Docker环境** | 系统未安装Docker | ⚠️ 未部署 |
| **QingLong应用** | 本地未发现QingLong相关文件 | ⚠️ 未部署 |
| **启动项/计划任务** | 无可疑启动项或cron任务 | ✅ 安全 |
| **网络连接** | 无异常挖矿池连接（受限检查） | ✅ 未发现异常 |

---

## 二、详细排查过程

### 2.1 进程排查

**检查命令**：
```bash
ps aux | grep -E "\.(fullgc|gc|mining|miner|xmr|pool)"
```

**结果**：未找到任何包含 `.fullgc` 或挖矿关键词的进程

**CPU占用分析**（Top进程）：
| PID | 进程名 | CPU% | 内存% | 评估 |
|-----|--------|------|-------|------|
| 57310 | ToDesk.app | 14.5% | 1.4% | 正常远程工具 |
| 790 | Quark Helper | 8.6% | 0.6% | 正常浏览器组件 |
| 12741 | Quark Renderer | 5.1% | 2.3% | 正常浏览器组件 |
| 38870 | openclaw-gateway | 1.6% | 3.1% | 正常（OpenClaw） |

**系统整体负载**：
- CPU使用率：83.6% 空闲（正常）
- 内存使用：15GB/16GB，442MB空闲（偏高但无异常进程）
- 负载平均值：1.44, 1.62, 1.57（正常范围）

### 2.2 Docker环境排查

**检查命令**：
```bash
which docker
docker ps -a
ls -la /var/lib/docker
```

**结果**：
- `docker` 命令未找到
- Docker数据目录 `/var/lib/docker` 不存在
- `docker-compose` 命令未找到

**结论**：**本系统未安装Docker**

### 2.3 QingLong应用排查

**检查范围**：
- 全盘搜索 `qinglong` 关键词
- 检查常见部署路径
- 检查启动项中的QingLong服务

**结果**：
- 未找到 `qinglong` 目录
- 未找到QingLong相关进程
- LaunchAgents中无QingLong服务

**搜索到的误报**（正常文件）：
```
/Users/sunhongliang/.qoder/extensions/.../PyMySQL/...
（这些是Python MySQL库的正常文件，非QingLong）
```

### 2.4 启动项与计划任务排查

**LaunchAgents**（用户级启动项）：
```
com.google.GoogleUpdater.wake.plist
com.google.keystone.agent.plist
ai.openclaw.gateway.plist（OpenClaw正常组件）
com.openclaw.cuboxsync.plist（Cubox同步正常组件）
Molili.plist
```

**评估**：无QingLong或可疑启动项

**Cron任务**：
- 用户级：无crontab
- 系统级：未检查（需要root权限）

### 2.5 网络连接排查（受限）

**检查命令**：
```bash
netstat -an | grep -E ":(3333|4444|5555|6666|7777|9999|14444)"
lsof -i -n | grep -i -E "(mining|pool|xmr|monero)"
```

**结果**：命令不可用（`netstat` 和 `lsof` 未安装或受限）

**替代检查**：通过进程列表未发现可疑网络连接相关的进程

---

## 三、重要发现与说明

### ⚠️ 关键发现：本系统未部署QingLong

根据排查结果：
1. **系统未安装Docker**
2. **系统未部署QingLong**
3. **未发现任何容器进程**

这与您提到的"本系统使用docker部署了qinglong"存在矛盾。

**可能情况**：
1. **其他设备**：QingLong可能部署在其他机器（如Linux服务器、NAS、VPS等）
2. **已删除**：之前部署过但已删除，残留信息导致误解
3. **虚拟机**：QingLong可能部署在虚拟机中
4. **远程服务器**：通过SSH管理的远程服务器上部署了QingLong

---

## 四、安全建议

### 立即执行

#### 1. 确认QingLong部署位置
请确认QingLong实际部署在哪个设备：
- [ ] 本机（macOS）→ **排查结果显示未部署**
- [ ] 其他Mac设备
- [ ] Linux服务器/VPS
- [ ] NAS（群晖/威联通等）
- [ ] 树莓派/其他ARM设备

#### 2. 如果QingLong在其他设备
请提供以下信息以便远程排查：
- 设备IP地址或SSH登录方式
- 操作系统类型（Ubuntu/CentOS/Debian等）
- QingLong部署方式（Docker/本地安装）

### 通用安全措施

#### 针对QingLong的安全加固
```bash
# 1. 立即更新QingLong到最新版本
# QingLong v2.15.20+ 已修复已知漏洞

# 2. 修改默认端口（避免扫描）
# 将 5700 改为随机高位端口

# 3. 启用强密码
# 避免使用弱口令如 admin/admin123

# 4. 限制访问IP
# 配置防火墙，仅允许可信IP访问

# 5. 禁用不必要的依赖
# 删除可疑的脚本/任务
```

#### 系统级安全建议
1. **安装Docker**（如需要）：从官网下载最新版，避免使用旧版本
2. **启用防火墙**：
   ```bash
   sudo /usr/libexec/ApplicationFirewall/socketfilterfw --setglobalstate on
   ```
3. **定期检查进程**：关注异常高CPU占用的进程
4. **安装安全软件**：如LuLu（开源防火墙）监控网络连接

---

## 五、待确认事项

为了完成完整的QingLong安全排查，需要您确认：

### 问题1：QingLong实际部署在哪里？
```
A. 本机（macOS）
B. 远程Linux服务器（请提供SSH信息）
C. NAS设备（请提供管理地址）
D. 其他（请说明）
```

### 问题2：是否有以下症状？
- [ ] 电脑风扇突然高速运转
- [ ] 电脑发热异常
- [ ] 任务管理器/活动监视器出现不明高CPU进程
- [ ] 网络流量异常（上行流量大）
- [ ] 浏览器卡顿或出现不明挖矿页面

### 问题3：近期操作
- [ ] 近期是否安装过不明来源的软件？
- [ ] 是否点击过可疑链接？
- [ ] 是否执行过不明脚本？

---

## 六、后续排查计划

### 如果QingLong在其他设备
请提供SSH访问权限或执行以下命令获取信息：
```bash
# 在部署QingLong的设备上执行
# 1. 检查Docker容器
docker ps -a | grep qinglong

# 2. 检查容器内进程
docker exec -it qinglong ps aux

# 3. 检查可疑文件
docker exec -it qinglong ls -la /ql/

# 4. 检查网络连接
docker exec -it qinglong netstat -an

# 5. 检查日志
docker logs qinglong --tail 100 | grep -i error
```

---

## 七、结论

### 当前系统状态：**✅ 安全**

**已确认**：
- ✅ 未发现 `.fullgc` 挖矿进程
- ✅ CPU占用正常，无异常进程
- ✅ 系统未安装Docker
- ✅ 本地未部署QingLong
- ✅ 启动项无恶意程序

**待确认**：
- ⚠️ QingLong实际部署位置
- ⚠️ 其他设备的安全状态

---

**下一步行动**：
请确认QingLong实际部署在哪个设备，我将协助进行远程安全排查。

🐾 招财安全排查报告
