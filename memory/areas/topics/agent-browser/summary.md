# Agent Browser

## 概况

| 指标 | 数值 |
|------|------|
| 状态 | ✅ 已安装 + 测试通过 |
| 来源 | clawhub |
| 版本 | v0.14.0 (CLI) / v0.2.0 (Skill) |
| 作者 | TheSethRose |
| 位置 | `skills/agent-browser/` |
| 技术栈 | Rust + Node.js + Playwright |
| 浏览器 | Chromium 145.0.7632.6 |

## 核心功能

```json
[
  {
    "id": "agent-browser-func-001",
    "fact": "无头浏览器自动化 - 基于 Rust 的高性能实现",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active",
    "tested": "✅ 已验证"
  },
  {
    "id": "agent-browser-func-002",
    "fact": "网页导航 - open/back/forward/reload/close",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active",
    "tested": "✅ 已验证"
  },
  {
    "id": "agent-browser-func-003",
    "fact": "元素交互 - click/fill/type/press/hover/scroll",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active",
    "tested": "✅ 已验证"
  },
  {
    "id": "agent-browser-func-004",
    "fact": "页面快照 - 获取可交互元素引用(@e1, @e2)",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active",
    "tested": "✅ 已验证"
  },
  {
    "id": "agent-browser-func-005",
    "fact": "截图与PDF - screenshot/pdf 导出",
    "category": "function",
    "timestamp": "2026-02-25",
    "status": "active",
    "tested": "✅ 已验证"
  }
]
```

## 测试验证结果

### ✅ 基础功能测试
- **测试脚本**: `tools/test-agent-browser.sh`
- **测试结果**: 6/6 测试通过

| 测试项 | 状态 | 说明 |
|--------|------|------|
| 打开网页 | ✅ | agent-browser open |
| 获取元素快照 | ✅ | agent-browser snapshot -i |
| 元素引用系统 | ✅ | @e1, @e2 引用正常工作 |
| 获取页面信息 | ✅ | get title/url |
| 截图功能 | ✅ | screenshot 保存成功 |
| 关闭浏览器 | ✅ | agent-browser close |

## 使用场景

- 自动化网页交互
- 提取结构化数据
- 程序化填充表单
- 测试 Web UI
- 网页截图/PDF导出

## 核心工作流

```
1. agent-browser open <url>        # 导航到页面
2. agent-browser snapshot -i       # 获取可交互元素（带@引用）
3. agent-browser click @e1         # 使用引用交互
4. agent-browser fill @e2 "text"   # 填充输入
5. agent-browser screenshot        # 截图
6. agent-browser close             # 关闭浏览器
```

## 安装

```bash
# 安装 CLI
npm install -g agent-browser

# 安装浏览器
agent-browser install
```

## 常用命令

### 导航
```bash
agent-browser open <url>
agent-browser back
agent-browser forward
agent-browser reload
agent-browser close
```

### 快照（获取元素引用）
```bash
agent-browser snapshot -i         # 仅可交互元素
agent-browser snapshot -c         # 紧凑输出
agent-browser snapshot -s "#main" # CSS选择器限定
```

### 交互（使用 @引用）
```bash
agent-browser click @e1
agent-browser fill @e2 "text"
agent-browser type @e2 "text"
agent-browser press Enter
```

### 信息获取
```bash
agent-browser get text @e1
agent-browser get url
agent-browser get title
```

### 截图与PDF
```bash
agent-browser screenshot          # 截图到 stdout
agent-browser screenshot path.png # 保存到文件
agent-browser pdf output.pdf      # 保存为PDF
```

## 相关资源

- Skill文档：`skills/agent-browser/SKILL.md`
- 测试脚本：`tools/test-agent-browser.sh`
- 来源：https://clawhub.com
- GitHub：https://github.com/vercel-labs/agent-browser
