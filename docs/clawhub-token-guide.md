# ClawHub API Token 获取指南

## 步骤1: 访问 ClawHub 网站

1. 打开浏览器
2. 访问: https://clawhub.com

## 步骤2: 登录账户

1. 点击页面右上角的 **"Login"** 或 **"Sign In"**
2. 输入邮箱: `15051766930@163.com`
3. 输入密码: (您的密码)
4. 点击登录

## 步骤3: 进入设置页面

登录后:
1. 点击右上角头像/用户名
2. 选择 **"Settings"** 或 **"设置"**
3. 找到 **"API Tokens"** 或 **"开发者设置"** 选项

## 步骤4: 生成 API Token

1. 点击 **"Generate New Token"** 或 **"创建新令牌"**
2. 输入令牌名称 (例如: "OpenClaw-Setup")
3. 选择权限范围 (建议: 读取 + 写入)
4. 点击 **"Create"** 或 **"生成"**

## 步骤5: 复制 Token

⚠️ **重要**: Token 只显示一次！

1. 复制生成的长字符串 (格式类似: `ch_xxxxxxxxxxxx`)
2. 保存到安全的地方

## 步骤6: 配置到 OpenClaw

在终端执行:

```bash
# 方法1: 直接登录
clawhub auth --token YOUR_TOKEN_HERE

# 方法2: 设置环境变量
export CLAWHUB_TOKEN="YOUR_TOKEN_HERE"

# 方法3: 添加到 ~/.zshrc 永久生效
echo 'export CLAWHUB_TOKEN="YOUR_TOKEN_HERE"' >> ~/.zshrc
source ~/.zshrc
```

## 步骤7: 验证登录

```bash
# 检查登录状态
clawhub whoami

# 应该显示您的用户名和邮箱
```

## 常见问题

### Q: 找不到 API Token 页面?
A: 尝试访问: https://clawhub.com/settings/tokens

### Q: Token 显示"Invalid"?
A: 确保复制完整，没有多余的空格

### Q: 提示权限不足?
A: 生成 Token 时选择更广泛的权限范围

## 获取 Token 后

配置完成后，可以享受:
- ✅ 更高的 API 配额
- ✅ 更少的速率限制
- ✅ 可以发布自己的 Skills
- ✅ 可以管理已安装的 Skills
