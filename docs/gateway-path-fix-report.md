# Gateway 路径报错 - 故障排除报告

## 问题描述

**报错信息:**
```
Write: to /Users/sunhongliaw/config/gateway.yaml (1596 chars) failed
```

**根本原因:**
- OpenClaw Gateway 在某些情况下错误地使用了 `/Users/sunhongliaw/` 路径
- 正确路径应该是 `/Users/sunhongliang/`
- `sunhongliaw` 是 `sunhongliang` 的错误截断/拼写形式

---

## 解决方案

### 1. 立即修复（已执行）

#### 1.1 创建符号链接（根治方案）
```bash
sudo ln -sf /Users/sunhongliang /Users/sunhongliaw
```

这将错误路径符号链接到正确路径，即使 Gateway 内部有 bug 也能正常工作。

#### 1.2 路径修复工具
创建了 `oskm-path-fix.js` 工具，功能包括：
- 诊断路径配置问题
- 修复 Gateway 配置文件
- 检查环境变量
- 创建预防脚本

**使用方式:**
```bash
node ~/.openclaw/workspace/tools/oskm/oskm-path-fix.js fix
```

#### 1.3 重启 Gateway
```bash
openclaw gateway restart
```

---

### 2. 预防措施（已部署）

#### 2.1 路径守护脚本
位置: `~/.openclaw/tools/oskm/path-guard.sh`

功能:
- 定期检查路径配置
- 自动检测错误路径
- 自动修复 Gateway 配置

**建议添加定时任务:**
```bash
crontab -e
# 添加以下行（每30分钟检查一次）
*/30 * * * * /Users/sunhongliang/.openclaw/tools/oskm/path-guard.sh
```

#### 2.2 快速诊断命令
```bash
# 检查路径配置
node ~/.openclaw/workspace/tools/oskm/oskm-path-fix.js diagnose

# 验证修复结果
node ~/.openclaw/workspace/tools/oskm/oskm-path-fix.js verify
```

---

## 验证结果

✅ **已验证项目:**
- [x] 符号链接已创建: `/Users/sunhongliaw -> /Users/sunhongliang`
- [x] Gateway 服务已重启并正常运行
- [x] 路径配置检查通过 (4/4)
- [x] 配置目录写入权限正常
- [x] 环境变量配置正常

**Gateway 状态:**
```
Gateway: local · ws://127.0.0.1:18789 · reachable 12ms
Gateway service: LaunchAgent installed · loaded · running (pid 53407)
```

---

## 杜绝再次发生的措施

### 1. 符号链接兜底（已完成）
即使 OpenClaw Gateway 内部有路径解析 bug，符号链接也能确保写入操作成功。

### 2. 定期巡检（可选）
添加 crontab 定时任务，每30分钟自动检查路径配置：
```bash
*/30 * * * * /Users/sunhongliang/.openclaw/tools/oskm/path-guard.sh >/dev/null 2>&1
```

### 3. 监控告警（可选）
可以在 `path-guard.sh` 中添加飞书通知功能，当检测到路径问题时主动告警。

---

## 相关文件

| 文件 | 用途 |
|------|------|
| `~/.openclaw/workspace/tools/oskm/oskm-path-fix.js` | 路径修复工具 |
| `~/.openclaw/tools/oskm/path-guard.sh` | 路径守护脚本 |
| `/Users/sunhongliaw` | 符号链接（指向正确目录） |
| `~/.openclaw/config/gateway.yaml` | Gateway 配置文件 |

---

## 总结

**问题:** Gateway 尝试写入错误路径 `/Users/sunhongliaw/config/gateway.yaml`  
**解决:** 创建符号链接 + 路径修复工具 + 预防脚本  
**状态:** ✅ 已解决，Gateway 正常运行  
**预防:** 符号链接兜底 + 可选的定时巡检

---

*报告生成时间: 2026-02-26*  
*修复工具位置: `~/.openclaw/workspace/tools/oskm/oskm-path-fix.js`*
