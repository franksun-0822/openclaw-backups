# ShimoDoc - 石墨文档 Python API 客户端

对接石墨文档的 Python API 客户端，支持文档读取、写入、导出等功能。

## ⚠️ 重要前提

使用此客户端需要先获取石墨文档的 **API Key**：

1. 访问石墨文档开发者平台：https://developer.shimo.im/
2. 注册开发者账号
3. 创建应用并获取 API Key

## 安装

```bash
# 保存文件
chmod +x ~/.openclaw/workspace/.pi/shimodoc.py

# 创建软接（可选）
ln -s ~/.openclaw/workspace/.pi/shimodoc.py /usr/local/bin/shimodoc
```

## 快速开始

### 1. 初始化配置

```bash
python3 ~/.openclaw/workspace/.pi/shimodoc.py init YOUR_API_KEY
```

### 2. 列出文件

```bash
python3 ~/.openclaw/workspace/.pi/shimodoc.py list
```

### 3. 获取文档内容

```bash
# 获取 HTML 格式
python3 ~/.openclaw/workspace/.pi/shimodoc.py get FILE_ID

# 获取 Markdown 格式
python3 ~/.openclaw/workspace/.pi/shimodoc.py get FILE_ID --format markdown
```

### 4. 创建文档

```bash
python3 ~/.openclaw/workspace/.pi/shimodoc.py create "我的文档" --content "文档内容"
```

### 5. 导出文档

```bash
# 导出为 PDF
python3 ~/.openclaw/workspace/.pi/shimodoc.py export FILE_ID --format pdf

# 导出为 Word
python3 ~/.openclaw/workspace/.pi/shimodoc.py export FILE_ID --format docx -o mydoc.docx
```

### 6. 搜索文档

```bash
python3 ~/.openclaw/workspace/.pi/shimodoc.py search "关键词"
```

## Python API 使用

```python
from shimodoc import ShimoDoc, ShimoConfig

# 初始化客户端
client = ShimoDoc()

# 列出文件
files = client.list_files()
for f in files:
    print(f"{f['name']} - {f['id']}")

# 获取文档内容
content = client.get_content('FILE_ID', format='markdown')
print(content)

# 创建新文档
result = client.create_document(
    title='新文档',
    content='# 标题\n\n正文内容',
    folder_id='FOLDER_ID'  # 可选
)

# 更新文档
client.update_document('FILE_ID', '# 更新后的内容')

# 导出文档
pdf_data = client.export_file('FILE_ID', 'pdf')
with open('output.pdf', 'wb') as f:
    f.write(pdf_data)

# 搜索文档
results = client.search('关键词', type='doc')
for r in results:
    print(f"{r['name']} ({r['type']})")

# 分享文档
client.share_file('FILE_ID', 'user@example.com', permission='write')
```

## 功能特性

- ✅ 文件列表查询
- ✅ 文档内容读取 (HTML/Markdown/Text)
- ✅ 文档创建 (文档/表格/幻灯片)
- ✅ 文档内容更新
- ✅ 文档导出 (PDF/Word/Excel/Markdown)
- ✅ 文件移动和删除
- ✅ 文件夹操作
- ✅ 文档搜索
- ✅ 协作分享

## API 限制

根据石墨文档的官方限制：
- 免费版：每日 1000 次 API 调用
- 专业版：每日 10000 次 API 调用
- 企业版：无限制

## 常见问题

### Q: 如何获取文件 ID？
A: 在石墨文档网页版中打开文档，URL 中的最后一部分就是文件 ID：
`https://shimo.im/docs/xxxxxxxx` → `xxxxxxxx` 就是文件 ID

### Q: 支持哪些文档类型？
A: 支持 doc (文档)、sheet (表格)、slide (幻灯片)、mindmap (思维导图)

### Q: 可以编辑表格吗？
A: 目前 API 主要支持文档内容的读写，复杂的表格编辑建议通过 Web 界面操作

## 相关链接

- 石墨文档：https://shimo.im
- 开发者平台：https://developer.shimo.im
- 官方 JavaScript SDK：https://github.com/shimo-open/shimo-js-sdk

## 注意

此客户端基于石墨文档 REST API 规范构建，实际可用性取决于石墨文档官方的 API 开放程度。某些功能可能需要企业版权限。
