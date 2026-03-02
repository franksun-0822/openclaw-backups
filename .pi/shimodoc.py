#!/usr/bin/env python3
"""
ShimoDoc - 石墨文档 Python API 客户端
支持文档的读取、写入、导出等功能

需要先在石墨文档开发者平台获取 API Key:
https://developer.shimo.im/
"""

import os
import json
import requests
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ShimoConfig:
    """石墨文档配置"""
    api_key: str
    base_url: str = "https://api.shimo.im/v1"
    timeout: int = 30

class ShimoDoc:
    """石墨文档 API 客户端"""
    
    def __init__(self, config: ShimoConfig = None):
        self.config = config or self._load_config()
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.config.api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'ShimoDoc-Python/1.0'
        })
    
    def _load_config(self) -> ShimoConfig:
        """从配置文件加载"""
        config_path = Path.home() / '.shimo' / 'config.json'
        if config_path.exists():
            with open(config_path) as f:
                data = json.load(f)
            return ShimoConfig(**data)
        else:
            raise ValueError("未找到石墨文档配置，请先设置 API Key")
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """发送 HTTP 请求"""
        url = f"{self.config.base_url}{endpoint}"
        try:
            response = self.session.request(
                method, 
                url, 
                timeout=self.config.timeout,
                **kwargs
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'error': str(e), 'success': False}
    
    # ==================== 文件操作 ====================
    
    def list_files(self, folder_id: str = None) -> List[Dict]:
        """
        列出文件/文件夹
        
        Args:
            folder_id: 文件夹 ID，为空则列出根目录
        """
        endpoint = f'/files?folderId={folder_id}' if folder_id else '/files'
        result = self._request('GET', endpoint)
        return result.get('data', [])
    
    def get_file_info(self, file_id: str) -> Dict:
        """获取文件信息"""
        return self._request('GET', f'/files/{file_id}')
    
    def create_document(self, title: str, content: str = '', folder_id: str = None) -> Dict:
        """
        创建新文档
        
        Args:
            title: 文档标题
            content: 文档内容（HTML 或纯文本）
            folder_id: 父文件夹 ID
        """
        data = {
            'title': title,
            'content': content,
            'type': 'doc'
        }
        if folder_id:
            data['folderId'] = folder_id
        
        return self._request('POST', '/files', json=data)
    
    def create_spreadsheet(self, title: str, folder_id: str = None) -> Dict:
        """创建电子表格"""
        data = {
            'title': title,
            'type': 'sheet'
        }
        if folder_id:
            data['folderId'] = folder_id
        
        return self._request('POST', '/files', json=data)
    
    def update_document(self, file_id: str, content: str) -> Dict:
        """更新文档内容"""
        return self._request('PUT', f'/files/{file_id}', json={
            'content': content
        })
    
    def delete_file(self, file_id: str) -> Dict:
        """删除文件"""
        return self._request('DELETE', f'/files/{file_id}')
    
    def move_file(self, file_id: str, target_folder_id: str) -> Dict:
        """移动文件"""
        return self._request('POST', f'/files/{file_id}/move', json={
            'targetFolderId': target_folder_id
        })
    
    # ==================== 内容操作 ====================
    
    def get_content(self, file_id: str, format: str = 'html') -> str:
        """
        获取文档内容
        
        Args:
            file_id: 文件 ID
            format: 返回格式 (html, markdown, text)
        """
        result = self._request('GET', f'/files/{file_id}/content?format={format}')
        return result.get('data', {}).get('content', '')
    
    def export_file(self, file_id: str, format: str = 'pdf') -> bytes:
        """
        导出文件
        
        Args:
            file_id: 文件 ID
            format: 导出格式 (pdf, docx, xlsx, md)
        """
        result = self._request('GET', f'/files/{file_id}/export?format={format}', stream=True)
        if isinstance(result, dict) and 'error' in result:
            raise Exception(result['error'])
        return result.content
    
    # ==================== 协作功能 ====================
    
    def share_file(self, file_id: str, email: str, permission: str = 'write') -> Dict:
        """
        分享文件
        
        Args:
            file_id: 文件 ID
            email: 用户邮箱
            permission: 权限 (read, write, comment)
        """
        return self._request('POST', f'/files/{file_id}/share', json={
            'email': email,
            'permission': permission
        })
    
    def get_collaborators(self, file_id: str) -> List[Dict]:
        """获取协作者列表"""
        result = self._request('GET', f'/files/{file_id}/collaborators')
        return result.get('data', [])
    
    # ==================== 搜索功能 ====================
    
    def search(self, keyword: str, type: str = None) -> List[Dict]:
        """
        搜索文件
        
        Args:
            keyword: 搜索关键词
            type: 文件类型筛选 (doc, sheet, slide)
        """
        params = {'keyword': keyword}
        if type:
            params['type'] = type
        
        result = self._request('GET', '/search', params=params)
        return result.get('data', [])
    
    # ==================== 文件夹操作 ====================
    
    def create_folder(self, name: str, parent_id: str = None) -> Dict:
        """创建文件夹"""
        data = {'name': name}
        if parent_id:
            data['parentId'] = parent_id
        return self._request('POST', '/folders', json=data)
    
    def list_folders(self, parent_id: str = None) -> List[Dict]:
        """列出文件夹"""
        endpoint = f'/folders?parentId={parent_id}' if parent_id else '/folders'
        result = self._request('GET', endpoint)
        return result.get('data', [])


class ShimoDocCLI:
    """命令行接口"""
    
    def __init__(self):
        self.client = None
    
    def init(self, api_key: str):
        """初始化配置"""
        config_dir = Path.home() / '.shimo'
        config_dir.mkdir(exist_ok=True)
        
        config = {
            'api_key': api_key,
            'base_url': 'https://api.shimo.im/v1'
        }
        
        config_file = config_dir / 'config.json'
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"✅ 配置已保存到 {config_file}")
    
    def list(self, folder_id: str = None):
        """列出文件"""
        client = ShimoDoc()
        files = client.list_files(folder_id)
        
        print(f"{'文件名':<40} {'类型':<10} {'ID':<30}")
        print("=" * 80)
        for f in files:
            print(f"{f.get('name','')[:38]:<40} {f.get('type',''):<10} {f.get('id',''):<30}")
    
    def get(self, file_id: str, format: str = 'html'):
        """获取文档内容"""
        client = ShimoDoc()
        content = client.get_content(file_id, format)
        print(content)
    
    def create(self, title: str, content: str = '', folder_id: str = None):
        """创建文档"""
        client = ShimoDoc()
        result = client.create_document(title, content, folder_id)
        
        if result.get('success'):
            print(f"✅ 文档创建成功")
            print(f"ID: {result.get('data', {}).get('id')}")
            print(f"URL: {result.get('data', {}).get('url')}")
        else:
            print(f"❌ 创建失败: {result.get('error')}")
    
    def export(self, file_id: str, format: str = 'pdf', output: str = None):
        """导出文档"""
        client = ShimoDoc()
        
        if not output:
            output = f"shimo_export_{file_id}.{format}"
        
        print(f"正在导出到 {output}...")
        data = client.export_file(file_id, format)
        
        with open(output, 'wb') as f:
            f.write(data)
        
        print(f"✅ 导出完成: {output}")
    
    def search(self, keyword: str):
        """搜索文档"""
        client = ShimoDoc()
        results = client.search(keyword)
        
        print(f"找到 {len(results)} 个结果:")
        for r in results:
            print(f"  - {r.get('name')} ({r.get('type')})")


def main():
    import argparse
    
    cli = ShimoDocCLI()
    parser = argparse.ArgumentParser(description='ShimoDoc - 石墨文档 CLI')
    subparsers = parser.add_subparsers(dest='command')
    
    # init
    init_parser = subparsers.add_parser('init', help='初始化配置')
    init_parser.add_argument('api_key', help='API Key')
    
    # list
    list_parser = subparsers.add_parser('list', help='列出文件')
    list_parser.add_argument('--folder', '-f', help='文件夹 ID')
    
    # get
    get_parser = subparsers.add_parser('get', help='获取文档内容')
    get_parser.add_argument('file_id', help='文件 ID')
    get_parser.add_argument('--format', default='html', choices=['html', 'markdown', 'text'])
    
    # create
    create_parser = subparsers.add_parser('create', help='创建文档')
    create_parser.add_argument('title', help='文档标题')
    create_parser.add_argument('--content', '-c', default='', help='文档内容')
    create_parser.add_argument('--folder', '-f', help='文件夹 ID')
    
    # export
    export_parser = subparsers.add_parser('export', help='导出文档')
    export_parser.add_argument('file_id', help='文件 ID')
    export_parser.add_argument('--format', default='pdf', choices=['pdf', 'docx', 'xlsx', 'md'])
    export_parser.add_argument('--output', '-o', help='输出文件')
    
    # search
    search_parser = subparsers.add_parser('search', help='搜索文档')
    search_parser.add_argument('keyword', help='搜索关键词')
    
    args = parser.parse_args()
    
    if args.command == 'init':
        cli.init(args.api_key)
    elif args.command == 'list':
        cli.list(args.folder)
    elif args.command == 'get':
        cli.get(args.file_id, args.format)
    elif args.command == 'create':
        cli.create(args.title, args.content, args.folder)
    elif args.command == 'export':
        cli.export(args.file_id, args.format, args.output)
    elif args.command == 'search':
        cli.search(args.keyword)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
