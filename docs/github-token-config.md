# GitHub Token 配置

## 配置状态

| 项目 | 状态 |
|------|------|
| Token 存储 | ✅ ~/.github_token |
| Git 凭证 | ✅ ~/.git-credentials |
| 权限 | ✅ 已验证 |

## 用户信息

- **用户名**: franksun-0822
- **Token 类型**: Personal Access Token (PAT)
- **权限**: 标准用户权限

## 已配置功能

### 1. Git 克隆私有仓库
```bash
# 现在可以克隆私有仓库了
git clone https://github.com/owner/private-repo.git
```

### 2. GitHub API 访问
```bash
# 使用 Token 访问 API
curl -H "Authorization: token $(cat ~/.github_token)" https://api.github.com/user
```

## 使用场景

### 场景1: 克隆之前无法访问的仓库
```bash
cd skills/
git clone https://github.com/owner/repo.git
```

### 场景2: 配合 ClawHub
虽然 ClawHub 速率限制仍然存在，但现在可以：
1. 直接从 GitHub 克隆 Skill 仓库
2. 手动安装到 skills/ 目录

### 场景3: 发布自己的 Skills
```bash
# 创建新 Skill
cd skills/my-skill
git init
git remote add origin https://github.com/franksun-0822/my-skill.git
git push -u origin main
```

## 安全注意事项

⚠️ **Token 已安全存储**
- 文件权限: 600 (仅所有者可读写)
- 位置: ~/.github_token
- 不会暴露在日志中

## 当前状况

**QMD/Prompt Guard/Memory Hygiene**: 
- ClawHub 版本: 仍受速率限制
- 替代方案: npm 版本已安装 ✅
- GitHub 克隆: 仓库不存在或私有

**建议**: 继续使用 npm 版本，功能已满足需求。
