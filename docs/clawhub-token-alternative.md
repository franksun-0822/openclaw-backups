# ClawHub API Token 替代查找位置

## 如果 Settings 中没有 API Tokens...

### 位置1: Developer 开发者页面
1. 点击头像/用户名
2. 查找 **"Developer"** 或 **"开发者"** 选项
3. 可能位于子菜单中

### 位置2: Account 账户页面
1. 进入 **"Account"** 或 **"账户设置"**
2. 查找 **"Integrations"** 或 **"集成"**
3. 或查找 **"API Access"** 或 **"API 访问"**

### 位置3: 直接访问链接
尝试直接访问这些 URL:
```
https://clawhub.com/settings/tokens
https://clawhub.com/developer/tokens
https://clawhub.com/account/api
```

### 位置4: Profile 个人资料
1. 点击 **"Profile"** 或 **"个人资料"**
2. 查找 **"Keys"**、**"Tokens"** 或 **"凭证"** 标签

### 位置5: 控制台/命令行
如果网页端没有，可能需要通过 CLI 生成:
```bash
# 尝试登录后自动生成
clawhub login
# 按照提示完成登录流程

# 检查是否已有 token
clawhub whoami
```

---

## 如果都找不到...

### 方案A: 联系支持
1. 查找页面底部的 **"Support"** 或 **"Help"**
2. 发送邮件询问 API Token 位置

### 方案B: 使用现有方式
其实 **不一定需要 Token**！
- 当前等待的 3 个 Skills 可以用其他方式:
  - **QMD**: ✅ npm 版本已装，功能完整
  - **Prompt Guard**: ✅ npm 版本已装
  - **Memory Hygiene**: ⏳ 可以稍后手动重试

### 方案C: 手动重试脚本
我已经设置了自动重试，也可以手动运行:
```bash
/Users/sunhongliang/.openclaw/workspace/tools/retry-clawhub-installs.sh
```

---

## 可能的界面变化

ClawHub 界面可能已经更新，API Tokens 可能被称为:
- Access Keys
- API Keys
- Personal Access Tokens
- Developer Tokens
- Integration Tokens

**请仔细查看 Settings 页面的所有选项卡和子菜单！**
