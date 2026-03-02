# ClawNotes - Apple 备忘录自动化工具

通过 AppleScript 和 Python 实现 macOS 备忘录的自动化操作。

## 📁 已创建的文件

| 文件 | 用途 |
|------|------|
| `clawnotes` | Bash CLI 工具 |
| `clawnotes.py` | Python API + CLI |
| `clawnotes-shortcuts` | 快捷指令集成 |

## 🚀 快速开始

### 1. 列出所有备忘录

```bash
# Bash 版本
~/.openclaw/workspace/.pi/clawnotes list

# Python 版本
python3 ~/.openclaw/workspace/.pi/clawnotes.py list
```

### 2. 创建备忘录

```bash
# 创建简单备忘录
~/.openclaw/workspace/.pi/clawnotes create "会议记录" "今天讨论了项目进度..."

# 在指定文件夹创建
~/.openclaw/workspace/.pi/clawnotes create "项目计划" "内容..." "工作"

# Python 版本
python3 ~/.openclaw/workspace/.pi/clawnotes.py create "标题" --body "内容"
```

### 3. 读取备忘录

```bash
~/.openclaw/workspace/.pi/clawnotes read "会议记录"
```

### 4. 搜索备忘录

```bash
~/.openclaw/workspace/.pi/clawnotes search "会议"
```

### 5. 更新备忘录

```bash
~/.openclaw/workspace/.pi/clawnotes update "会议记录" "更新后的内容..."
```

### 6. 追加内容

```bash
~/.openclaw/workspace/.pi/clawnotes append "会议记录" "补充：下次会议安排在周五"
```

### 7. 删除备忘录

```bash
~/.openclaw/workspace/.pi/clawnotes delete "旧的备忘录"
```

## 📝 高级功能

### 创建待办清单

```bash
python3 ~/.openclaw/workspace/.pi/clawnotes.py todo "买牛奶" "去健身房" "预约医生"
```

### 添加到每日日志

```bash
python3 ~/.openclaw/workspace/.pi/clawnotes.py log "完成了API对接功能"
```

### 导出备忘录

```bash
~/.openclaw/workspace/.pi/clawnotes export "会议记录" ~/Documents/meeting.txt
```

## 🐍 Python API 使用

```python
from clawnotes import ClawNotes

notes = ClawNotes()

# 列出所有备忘录
items = notes.list_notes()
for item in items:
    print(f"{item['title']} - {item['modified']}")

# 创建备忘录
notes.create_note("新备忘录", "内容...")

# 创建待办清单
notes.create_todo(["任务1", "任务2", "任务3"])

# 添加到每日日志
notes.add_to_daily_log("今天完成了重要功能")

# 搜索
results = notes.search_notes("会议")
for r in results:
    print(r['title'])

# 读取内容
content = notes.read_note("会议记录")
print(content)

# 更新内容
notes.update_note("会议记录", "更新后的完整内容...")

# 追加内容
notes.append_note("会议记录", "补充内容...")

# 删除
notes.delete_note("旧的备忘录")
```

## 🔧 创建快捷指令（高级）

### 方式 1: 通过命令行运行快捷指令

```bash
# 列出所有快捷指令
~/.openclaw/workspace/.pi/clawnotes-shortcuts list

# 运行快捷指令
~/.openclaw/workspace/.pi/clawnotes-shortcuts run "我的备忘录快捷指令"
```

### 方式 2: 在 Shortcuts 应用中创建

1. 打开 Shortcuts 应用
2. 创建新快捷指令
3. 添加"运行 AppleScript" 操作
4. 粘贴以下脚本：

```applescript
tell application "Notes"
    make new note with properties {name:"自动化备忘录", body:"由快捷指令创建"}
end tell
```

5. 保存并运行

## 🎯 AI 集成示例

### 自动记录 AI 对话

```python
from clawnotes import ClawNotes

class AINotesLogger:
    def __init__(self):
        self.notes = ClawNotes()
    
    def log_conversation(self, topic: str, summary: str):
        """记录 AI 对话摘要"""
        title = f"AI对话 {topic} {datetime.now().strftime('%m-%d %H:%M')}"
        self.notes.create_note(title, summary)
    
    def log_insight(self, insight: str):
        """记录重要洞察"""
        self.notes.add_to_daily_log(f"💡 洞察: {insight}")
    
    def create_task(self, tasks: list):
        """创建任务清单"""
        self.notes.create_todo(tasks)

# 使用示例
logger = AINotesLogger()
logger.log_conversation("项目规划", "讨论了新功能的设计方案...")
logger.log_insight("AI自动化的关键在于权限管理")
logger.create_task(["完成API文档", "测试新功能", "发布更新"])
```

## ⚠️ 首次使用注意事项

1. **权限申请**：首次运行时，系统会提示授权备忘录访问权限，请点击"允许"

2. **辅助功能权限**：如果使用 peekaboo 控制 UI，需要在：
   - 系统设置 > 隐私与安全性 > 辅助功能
   - 添加并授权 Terminal

3. **运行权限**：确保脚本有执行权限：
   ```bash
   chmod +x ~/.openclaw/workspace/.pi/clawnotes
   chmod +x ~/.openclaw/workspace/.pi/clawnotes.py
   ```

## 📋 命令对照表

| 操作 | Bash | Python |
|------|------|--------|
| 列出 | `clawnotes list` | `python3 clawnotes.py list` |
| 创建 | `clawnotes create "标题" "内容"` | `python3 clawnotes.py create "标题" --body "内容"` |
| 读取 | `clawnotes read "标题"` | `python3 clawnotes.py read "标题"` |
| 更新 | `clawnotes update "标题" "内容"` | `python3 clawnotes.py update "标题" "内容"` |
| 追加 | `clawnotes append "标题" "内容"` | - |
| 删除 | `clawnotes delete "标题"` | `python3 clawnotes.py delete "标题"` |
| 搜索 | `clawnotes search "关键词"` | `python3 clawnotes.py search "关键词"` |
| 导出 | `clawnotes export "标题"` | - |
| 待办 | - | `python3 clawnotes.py todo "任务1" "任务2"` |
| 日志 | - | `python3 clawnotes.py log "内容"` |

## 🔗 相关链接

- AppleScript 备忘录文档：https://developer.apple.com/library/archive/documentation/LanguagesUtilities/Conceptual/MacAutomationScriptingGuide/Notes.html
- macOS 快捷指令：https://support.apple.com/guide/shortcuts-mac/welcome/mac

## 🎉 自动化场景示例

### 场景 1: 每日自动日志
```bash
# 添加到 crontab，每天 18:00 创建日志
0 18 * * * python3 ~/.openclaw/workspace/.pi/clawnotes.py log "今日工作总结"
```

### 场景 2: 会议自动记录
```python
# 在会议开始时自动创建备忘录
notes.create_note(f"会议记录 {datetime.now().strftime('%Y-%m-%d %H:%M')}", 
                  "参会人员：\n议题：\n\n讨论内容：\n\n结论：\n\n待办事项：")
```

### 场景 3: 快速待办
```bash
# 一键创建今日待办
python3 ~/.openclaw/workspace/.pi/clawnotes.py todo \
    "回复邮件" "完成报告" "参加会议" "锻炼身体"
```

---

需要帮助？告诉我你想实现的具体自动化场景！ 🚀
