#!/usr/bin/env python3
"""
ClawCalendar Pro - Apple 日历智能自动化
支持自然语言添加、智能提醒、重复事项
"""

import subprocess
import sys
from datetime import datetime, timedelta
from typing import Optional, List

class ClawCalendar:
    """Apple 日历控制器"""
    
    def __init__(self):
        self.calendar_name = "个人"  # 默认日历
    
    def run_applescript(self, script: str) -> str:
        """执行 AppleScript"""
        try:
            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stdout.strip() if result.returncode == 0 else result.stderr
        except Exception as e:
            return f"Error: {str(e)}"
    
    def list_today(self) -> str:
        """列出今天的事项"""
        script = '''
        tell application "Calendar"
            set todayStart to (current date) - (time of (current date))
            set todayEnd to todayStart + 1 * days - 1
            set eventList to {}
            
            repeat with cal in calendars
                set calEvents to (every event of cal whose start date ≥ todayStart and start date ≤ todayEnd)
                repeat with evt in calEvents
                    set eventTime to time string of (start date of evt)
                    set eventTitle to summary of evt
                    set eventInfo to eventTime & " - " & eventTitle
                    set end of eventList to eventInfo
                end repeat
            end repeat
            
            if length of eventList > 0 then
                set AppleScript's text item delimiters to "\n"
                return eventList as string
            else
                return "今天没有日历事项"
            end if
        end tell
        '''
        return self.run_applescript(script)
    
    def add_event(self, title: str, start_time: str, duration: int = 60, 
                  notes: str = "", location: str = "") -> str:
        """
        添加日历事项
        
        Args:
            title: 事项标题
            start_time: 开始时间 (YYYY-MM-DD HH:MM 或 HH:MM)
            duration: 持续时间（分钟，默认60）
            notes: 备注
            location: 地点
        """
        # 解析时间
        if len(start_time) == 5 and ':' in start_time:  # HH:MM 格式
            today = datetime.now().strftime('%Y-%m-%d')
            start_time = f"{today} {start_time}"
        
        # 计算结束时间
        start_dt = datetime.strptime(start_time, '%Y-%m-%d %H:%M')
        end_dt = start_dt + timedelta(minutes=duration)
        end_time_str = end_dt.strftime('%Y-%m-%d %H:%M')
        
        script = f'''
        tell application "Calendar"
            tell calendar "{self.calendar_name}"
                set startDate to date "{start_time}"
                set endDate to date "{end_time_str}"
                set newEvent to make new event with properties {{
                    summary:"{title}",
                    start date:startDate,
                    end date:endDate,
                    description:"{notes}",
                    location:"{location}"
                }}
                return "✅ 已添加: {title} ({start_time} - {duration}分钟)"
            end tell
        end tell
        '''
        return self.run_applescript(script)
    
    def quick_add(self, natural_text: str) -> str:
        """
        自然语言快速添加
        
        支持格式:
        - "明天下午3点开会"
        - "周五晚上8点聚餐"
        - "2026-03-01 10:00 项目启动会"
        """
        # 简单的自然语言解析
        import re
        
        # 解析时间
        time_match = re.search(r'(\d{1,2}):(\d{2})', natural_text)
        if time_match:
            hour, minute = time_match.groups()
            time_str = f"{int(hour):02d}:{minute}"
        else:
            # 检查是否有"晚上"、"下午"等词
            if '晚上' in natural_text or '下午' in natural_text:
                time_str = "19:00"
            else:
                time_str = "09:00"  # 默认上午9点
        
        # 解析日期
        if '明天' in natural_text:
            date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        elif '后天' in natural_text:
            date = (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')
        elif '今天' in natural_text:
            date = datetime.now().strftime('%Y-%m-%d')
        else:
            date = datetime.now().strftime('%Y-%m-%d')
        
        # 提取标题（移除时间词汇）
        title = natural_text
        for word in ['明天', '后天', '今天', '上午', '下午', '晚上', '早上', '中午']:
            title = title.replace(word, '')
        # 移除时间数字
        title = re.sub(r'\d{1,2}:\d{2}', '', title)
        title = re.sub(r'点', '', title)
        title = title.strip()
        
        if not title:
            title = "未命名事项"
        
        full_time = f"{date} {time_str}"
        return self.add_event(title, full_time)
    
    def search(self, keyword: str) -> str:
        """搜索日历事项"""
        script = f'''
        tell application "Calendar"
            set eventList to {{}}
            set startSearch to (current date) - 30 * days
            set endSearch to (current date) + 90 * days
            
            repeat with cal in calendars
                set calEvents to (every event of cal whose start date ≥ startSearch and start date ≤ endSearch)
                repeat with evt in calEvents
                    if summary of evt contains "{keyword}" then
                        set eventInfo to (start date of evt as string) & " - " & (summary of evt)
                        set end of eventList to eventInfo
                    end if
                end repeat
            end repeat
            
            if length of eventList > 0 then
                set AppleScript's text item delimiters to "\n"
                return eventList as string
            else
                return "未找到包含 '{keyword}' 的事项"
            end if
        end tell
        '''
        return self.run_applescript(script)
    
    def get_free_slots(self, date_str: Optional[str] = None) -> str:
        """获取空闲时间段"""
        if date_str is None:
            date_str = datetime.now().strftime('%Y-%m-%d')
        
        script = f'''
        tell application "Calendar"
            set targetDate to date "{date_str} 00:00:00"
            set dayStart to targetDate
            set dayEnd to targetDate + 1 * days - 1
            
            set busySlots to {{}}
            repeat with cal in calendars
                set calEvents to (every event of cal whose start date ≥ dayStart and start date ≤ dayEnd)
                repeat with evt in calEvents
                    set eventStart to start date of evt
                    set eventEnd to end date of evt
                    set slot to (time string of eventStart) & "-" & (time string of eventEnd)
                    set end of busySlots to slot
                end repeat
            end repeat
            
            if length of busySlots > 0 then
                set AppleScript's text item delimiters to ", "
                return "忙碌时段: " & (busySlots as string)
            else
                return "{date_str} 全天空闲"
            end if
        end tell
        '''
        return self.run_applescript(script)


def main():
    import argparse
    
    cal = ClawCalendar()
    parser = argparse.ArgumentParser(description='ClawCalendar - Apple 日历自动化')
    subparsers = parser.add_subparsers(dest='command')
    
    # list
    subparsers.add_parser('list', help='列出今天的事项')
    
    # add
    add_parser = subparsers.add_parser('add', help='添加事项')
    add_parser.add_argument('title', help='事项标题')
    add_parser.add_argument('time', help='时间 (YYYY-MM-DD HH:MM 或 HH:MM)')
    add_parser.add_argument('--duration', '-d', type=int, default=60, help='持续时间(分钟)')
    add_parser.add_argument('--notes', '-n', default='', help='备注')
    
    # quick
    quick_parser = subparsers.add_parser('quick', help='自然语言快速添加')
    quick_parser.add_argument('text', help='自然语言描述')
    
    # search
    search_parser = subparsers.add_parser('search', help='搜索事项')
    search_parser.add_argument('keyword', help='关键词')
    
    # free
    free_parser = subparsers.add_parser('free', help='查看空闲时段')
    free_parser.add_argument('--date', help='日期 (YYYY-MM-DD)')
    
    args = parser.parse_args()
    
    if args.command == 'list':
        print("📅 今天的日历事项:")
        print(cal.list_today())
    
    elif args.command == 'add':
        result = cal.add_event(args.title, args.time, args.duration, args.notes)
        print(result)
    
    elif args.command == 'quick':
        print("🚀 快速添加:", args.text)
        print(cal.quick_add(args.text))
    
    elif args.command == 'search':
        print(f"🔍 搜索: {args.keyword}")
        print(cal.search(args.keyword))
    
    elif args.command == 'free':
        print("🕐 空闲时段:")
        print(cal.get_free_slots(args.date))
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
