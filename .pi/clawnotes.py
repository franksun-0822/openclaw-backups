#!/usr/bin/env python3
"""
ClawNotes Python - Apple 备忘录自动化工具
支持更复杂的操作和 AI 集成
"""

import subprocess
import json
import re
from datetime import datetime
from typing import List, Dict, Optional

class ClawNotes:
    """Apple 备忘录控制器"""
    
    def __init__(self):
        self.app_name = "Notes"
    
    def _run_applescript(self, script: str) -> str:
        """执行 AppleScript"""
        try:
            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                return result.stdout.strip()
            else:
                return f"Error: {result.stderr}"
        except subprocess.TimeoutExpired:
            return "Error: AppleScript timeout"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def list_notes(self) -> List[Dict]:
        """列出所有备忘录"""
        script = '''
        tell application "Notes"
            set noteList to {}
            repeat with eachNote in notes
                set noteInfo to {|­­name|:name of eachNote, |­­modified|:modification date of eachNote as string}
                set end of noteList to noteInfo
            end repeat
            return noteList
        end tell
        '''
        # 简化版本返回文本
        script = '''
        tell application "Notes"
            set output to ""
            repeat with eachNote in notes
                set output to output & (name of eachNote) & "|" & (modification date of eachNote) & "\\n"
            end repeat
            return output
        end tell
        '''
        result = self._run_applescript(script)
        
        notes = []
        for line in result.split('\n'):
            if '|' in line:
                parts = line.split('|')
                if len(parts) >= 2:
                    notes.append({
                        'title': parts[0].strip(),
                        'modified': parts[1].strip()
                    })
        return notes
    
    def search_notes(self, keyword: str) -> List[Dict]:
        """搜索备忘录"""
        script = f'''
        tell application "Notes"
            set output to ""
            repeat with eachNote in notes
                set noteTitle to name of eachNote
                set noteBody to body of eachNote as string
                if noteTitle contains "{keyword}" or noteBody contains "{keyword}" then
                    set output to output & noteTitle & "\\n"
                end if
            end repeat
            return output
        end tell
        '''
        result = self._run_applescript(script)
        return [{'title': line.strip()} for line in result.split('\n') if line.strip()]
    
    def create_note(self, title: str, body: str = "", folder: str = None) -> str:
        """创建备忘录"""
        # 转义引号
        title = title.replace('"', '\\"')
        body = body.replace('"', '\\"')
        
        if folder:
            folder = folder.replace('"', '\\"')
            script = f'''
            tell application "Notes"
                try
                    set targetFolder to folder "{folder}"
                on error
                    make new folder with properties {{name:"{folder}"}}
                    set targetFolder to folder "{folder}"
                end try
                tell targetFolder
                    make new note with properties {{name:"{title}", body:"{body}"}}
                end tell
                return "✅ 备忘录已创建"
            end tell
            '''
        else:
            script = f'''
            tell application "Notes"
                make new note with properties {{name:"{title}", body:"{body}"}}
                return "✅ 备忘录已创建"
            end tell
            '''
        return self._run_applescript(script)
    
    def read_note(self, title: str) -> str:
        """读取备忘录"""
        title = title.replace('"', '\\"')
        script = f'''
        tell application "Notes"
            repeat with eachNote in notes
                if name of eachNote is "{title}" then
                    return body of eachNote as string
                end if
            end repeat
            return "❌ 未找到备忘录"
        end tell
        '''
        return self._run_applescript(script)
    
    def update_note(self, title: str, new_body: str) -> str:
        """更新备忘录"""
        title = title.replace('"', '\\"')
        new_body = new_body.replace('"', '\\"')
        
        script = f'''
        tell application "Notes"
            repeat with eachNote in notes
                if name of eachNote is "{title}" then
                    set body of eachNote to "{new_body}"
                    return "✅ 备忘录已更新"
                end if
            end repeat
            return "❌ 未找到备忘录"
        end tell
        '''
        return self._run_applescript(script)
    
    def append_note(self, title: str, content: str) -> str:
        """追加内容"""
        title = title.replace('"', '\\"')
        content = content.replace('"', '\\"')
        
        script = f'''
        tell application "Notes"
            repeat with eachNote in notes
                if name of eachNote is "{title}" then
                    set oldBody to body of eachNote as string
                    set body of eachNote to oldBody & "\\n\\n" & "{content}"
                    return "✅ 内容已追加"
                end if
            end repeat
            return "❌ 未找到备忘录"
        end tell
        '''
        return self._run_applescript(script)
    
    def delete_note(self, title: str) -> str:
        """删除备忘录"""
        title = title.replace('"', '\\"')
        script = f'''
        tell application "Notes"
            repeat with eachNote in notes
                if name of eachNote is "{title}" then
                    delete eachNote
                    return "✅ 备忘录已删除"
                end if
            end repeat
            return "❌ 未找到备忘录"
        end tell
        '''
        return self._run_applescript(script)
    
    def create_todo(self, items: List[str]) -> str:
        """创建待办清单"""
        title = f"待办事项 {datetime.now().strftime('%m-%d %H:%M')}"
        body = "\n".join([f"☐ {item}" for item in items])
        return self.create_note(title, body)
    
    def add_to_daily_log(self, content: str) -> str:
        """添加到每日日志"""
        today = datetime.now().strftime('%Y-%m-%d')
        title = f"日志 {today}"
        
        # 检查是否存在
        notes = self.list_notes()
        exists = any(n['title'] == title for n in notes)
        
        if exists:
            return self.append_note(title, f"[{datetime.now().strftime('%H:%M')}] {content}")
        else:
            return self.create_note(title, f"[{datetime.now().strftime('%H:%M')}] {content}")


def main():
    import argparse
    
    notes = ClawNotes()
    parser = argparse.ArgumentParser(description='ClawNotes - Apple 备忘录自动化')
    subparsers = parser.add_subparsers(dest='command')
    
    # list
    subparsers.add_parser('list', help='列出所有备忘录')
    
    # search
    search_parser = subparsers.add_parser('search', help='搜索备忘录')
    search_parser.add_argument('keyword', help='搜索关键词')
    
    # create
    create_parser = subparsers.add_parser('create', help='创建备忘录')
    create_parser.add_argument('title', help='标题')
    create_parser.add_argument('--body', '-b', default='', help='内容')
    create_parser.add_argument('--folder', '-f', help='文件夹')
    
    # read
    read_parser = subparsers.add_parser('read', help='读取备忘录')
    read_parser.add_argument('title', help='标题')
    
    # update
    update_parser = subparsers.add_parser('update', help='更新备忘录')
    update_parser.add_argument('title', help='标题')
    update_parser.add_argument('body', help='新内容')
    
    # append
    append_parser = subparsers.add_parser('append', help='追加内容')
    append_parser.add_argument('title', help='标题')
    append_parser.add_argument('content', help='追加的内容')
    
    # delete
    delete_parser = subparsers.add_parser('delete', help='删除备忘录')
    delete_parser.add_argument('title', help='标题')
    
    # todo
    todo_parser = subparsers.add_parser('todo', help='创建待办清单')
    todo_parser.add_argument('items', nargs='+', help='待办事项')
    
    # log
    log_parser = subparsers.add_parser('log', help='添加到每日日志')
    log_parser.add_argument('content', help='日志内容')
    
    args = parser.parse_args()
    
    if args.command == 'list':
        items = notes.list_notes()
        print(f"{'标题':<40} {'修改时间':<20}")
        print("=" * 60)
        for item in items:
            print(f"{item['title'][:38]:<40} {item.get('modified', ''):<20}")
    
    elif args.command == 'search':
        items = notes.search_notes(args.keyword)
        print(f"找到 {len(items)} 个结果:")
        for item in items:
            print(f"  - {item['title']}")
    
    elif args.command == 'create':
        result = notes.create_note(args.title, args.body, args.folder)
        print(result)
    
    elif args.command == 'read':
        content = notes.read_note(args.title)
        print(content)
    
    elif args.command == 'update':
        result = notes.update_note(args.title, args.body)
        print(result)
    
    elif args.command == 'append':
        result = notes.append_note(args.title, args.content)
        print(result)
    
    elif args.command == 'delete':
        result = notes.delete_note(args.title)
        print(result)
    
    elif args.command == 'todo':
        result = notes.create_todo(args.items)
        print(result)
    
    elif args.command == 'log':
        result = notes.add_to_daily_log(args.content)
        print(result)
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
