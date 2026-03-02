# OpenClaw 对话备份 - 云端同步指南

## ⚠️ 当前状态

| 项目 | 状态 | 说明 |
|------|------|------|
| **本地备份** | ✅ 正常 | 所有数据已安全备份到本地 |
| **GitHub Token** | ⚠️ 权限不足 | Token无法写入仓库（403错误） |
| **云端同步** | ⏳ 待解决 | 需要更新Token权限 |

## 🔧 问题原因

GitHub Token 权限不足，无法推送代码到仓库。

错误信息：
```
fatal: unable to access: The requested URL returned error: 403
```

## 🛠️ 解决方案

### Step 1: 生成新的 GitHub Token

1. 访问 https://github.com/settings/tokens/new
2. **Note**: OpenClaw Backup Token
3. **Expiration**: 90 days（或选择No expiration）
4. **Select scopes**（必须勾选）：
   - ✅ **repo**（完整仓库访问权限）
     - ✅ repo:status
     - ✅ repo_deployment
     - ✅ repo:invite
     - ✅ repo:contents
     - ✅ repo:metadata

5. 点击 **Generate token**
6. **立即复制Token**（页面关闭后无法再次查看！）

### Step 2: 更新本地Token

```bash
# 保存新Token
echo "ghp_你的新Token" > ~/.openclaw/workspace/backups/.github_token

# 测试推送
cd ~/.openclaw/workspace/backups/conversation-repo
git push -u origin main
```

### Step 3: 验证成功

如果看到以下输出，说明成功：
```
✅ 推送成功
📎 仓库地址: https://github.com/franksun-0822/openclaw-backups
```

## 📁 本地备份安全

**即使云端暂时无法同步，你的数据也是安全的！**

备份位置：
```
~/.openclaw/workspace/backups/conversation-repo/
├── conversations/     # 完整对话记录（jsonl）
├── memory/            # 记忆系统
├── configs/           # 配置文件
└── BACKUP_REPORT_*.md # 备份报告
```

- 每天21:00自动备份到本地
- 本地保留30天历史
- 随时可以手动推送到GitHub

## 🔄 恢复数据

如果需要从本地备份恢复：

```bash
# 1. 恢复对话记录
cp -r ~/.openclaw/workspace/backups/conversation-repo/conversations/* \
      ~/.openclaw/agents/main/sessions/

# 2. 恢复记忆系统
cp -r ~/.openclaw/workspace/backups/conversation-repo/memory/* \
      ~/.openclaw/workspace/memory/

# 3. 恢复配置
cp ~/.openclaw/workspace/backups/conversation-repo/configs/latest/* \
   ~/.openclaw/workspace/
```

## 💡 替代方案

如果GitHub Token问题暂时无法解决，可以使用以下替代方案：

### 方案A：iCloud同步
```bash
# 创建iCloud同步目录
ln -s ~/.openclaw/workspace/backups/conversation-repo \
       ~/Library/Mobile\ Documents/com~apple~CloudDocs/OpenClaw-Backups
```

### 方案B：定期手动导出
```bash
# 每周手动打包备份
cd ~/.openclaw/workspace/backups
tar czf conversation-backup-$(date +%Y%m%d).tar.gz conversation-repo/
```

### 方案C：使用其他Git平台
```bash
# 配置Gitee（国内访问快）
git remote add gitee https://gitee.com/用户名/仓库名.git
git push gitee main
```

## 📞 需要帮助？

如果以上步骤无法解决问题，可以：

1. **检查Token权限**: 访问 https://github.com/settings/tokens 查看Token详情
2. **检查仓库权限**: 确保Token所属账号有 `openclaw-backups` 仓库的写入权限
3. **重新生成Token**: 删除旧Token，按上述步骤重新生成

---

**当前数据已安全保存在本地，随时可以恢复！** 🛡️
