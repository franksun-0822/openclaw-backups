# 🖍️ 蜡笔小新登录系统

一个完整的用户登录系统，包含数据库、后端API和前端页面，登录成功后自动跳转到优酷视频。

## 📁 项目结构

```
shinchan-login-system/
├── server.js              # 后端服务器 (Express + SQLite)
├── package.json           # 项目依赖
├── users.db               # SQLite数据库 (自动创建)
├── README.md              # 项目说明
└── public/                # 前端文件
    ├── index.html         # 登录/注册页面
    └── welcome.html       # 登录成功页面
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd shinchan-login-system
npm install
```

### 2. 启动服务器

```bash
npm start
```

服务器将在 `http://localhost:3000` 启动

### 3. 访问系统

在浏览器中打开: `http://localhost:3000`

## 📝 测试账号

系统预置了以下测试账号：

| 用户名 | 密码 | 邮箱 |
|--------|------|------|
| shinchan | 123456 | shinchan@test.com |
| xiaoxin | xiaoxin666 | xiaoxin@test.com |
| admin | admin888 | admin@test.com |

## 🔌 API接口

### 登录
```http
POST /api/login
Content-Type: application/json

{
    "username": "shinchan",
    "password": "123456"
}
```

### 注册
```http
POST /api/register
Content-Type: application/json

{
    "username": "newuser",
    "email": "newuser@test.com",
    "password": "password123"
}
```

### 查看所有用户
```http
GET /api/users
```

## 🎨 功能特点

- ✅ 用户注册/登录
- ✅ 密码加密存储 (bcrypt)
- ✅ 登录状态保持 (localStorage/sessionStorage)
- ✅ 登录成功后自动跳转优酷视频
- ✅ 5秒倒计时提示
- ✅ 精美的蜡笔小新主题UI
- ✅ 响应式设计，支持移动端

## 🛠️ 技术栈

- **后端**: Node.js + Express
- **数据库**: SQLite3
- **前端**: HTML5 + CSS3 + JavaScript
- **密码加密**: bcryptjs
- **跨域支持**: CORS

## 📱 页面流程

1. **登录页** (`/`) 
   - 输入用户名/密码
   - 支持切换到注册模式
   - 登录成功后跳转到欢迎页

2. **欢迎页** (`/welcome.html`)
   - 显示登录成功信息
   - 展示用户信息
   - 5秒倒计时自动跳转优酷
   - 可手动点击立即跳转
   - 支持退出登录

3. **优酷视频** (`https://www.youku.com`)
   - 自动跳转目标页面

## 🔒 安全特性

- 密码使用 bcrypt 加密存储
- 防止SQL注入 (使用参数化查询)
- 用户名和邮箱唯一性校验
- 密码最小长度限制 (6位)

## 🐛 故障排除

### 端口被占用
如果3000端口被占用，修改 `server.js` 中的 `PORT` 变量：
```javascript
const PORT = 3001; // 改为其他端口
```

### 依赖安装失败
尝试使用淘宝镜像：
```bash
npm install --registry=https://registry.npmmirror.com
```

## 📝 许可证

MIT License

---

🐾 动感光波~ 哔哔哔哔！
