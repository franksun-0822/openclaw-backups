#!/usr/bin/env python3
"""
热更新机制实现
文件监听 + 自动重载配置
"""

import os
import time
import yaml
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class ConfigReloader(FileSystemEventHandler):
    """配置文件热重载处理器"""
    
    def __init__(self, engine_class, config_dir):
        self.engine_class = engine_class
        self.config_dir = Path(config_dir)
        self.last_reload = 0
        self.cooldown = 2  # 冷却时间2秒
        
    def on_modified(self, event):
        if event.is_directory:
            return
        
        if not event.src_path.endswith('.yaml'):
            return
        
        # 冷却期检查
        current_time = time.time()
        if current_time - self.last_reload < self.cooldown:
            return
        
        self.last_reload = current_time
        
        print(f"\n🔄 配置文件修改: {event.src_path}")
        print("   重新加载引擎...")
        
        # 触发重载
        try:
            self.reload_engine()
            print("   ✅ 重载成功")
        except Exception as e:
            print(f"   ❌ 重载失败: {e}")
    
    def reload_engine(self):
        """重新加载引擎"""
        # 创建新实例，自动加载最新配置
        new_engine = self.engine_class()
        return new_engine


def start_hot_reload(engine_class, config_dir):
    """
    启动热更新监听
    
    Args:
        engine_class: 引擎类（如OptimizationEngine）
        config_dir: 配置目录路径
    """
    print("="*60)
    print("启动热更新监听")
    print("="*60)
    print(f"监听目录: {config_dir}")
    print(f"文件类型: *.yaml")
    print(f"冷却时间: 2秒")
    print("="*60)
    
    event_handler = ConfigReloader(engine_class, config_dir)
    observer = Observer()
    observer.schedule(event_handler, config_dir, recursive=True)
    observer.start()
    
    try:
        print("\n👀 正在监听配置变化...")
        print("   按 Ctrl+C 停止\n")
        
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 停止监听")
        observer.stop()
    
    observer.join()


def manual_reload_demo():
    """
    手动重载演示
    不需要watchdog，通过重新创建实例实现
    """
    import sys
    sys.path.insert(0, '/Users/sunhongliang/.openclaw/workspace/memory')
    
    from optimization_engine import OptimizationEngine
    
    print("="*60)
    print("手动热更新演示")
    print("="*60)
    
    # 初始引擎
    engine = OptimizationEngine()
    print(f"\n1. 初始引擎")
    print(f"   快速模式数量: {len(engine.fast_patterns)}")
    
    # 模拟配置修改（用户手动修改文件）
    print(f"\n2. 请手动修改配置")
    print(f"   文件: ~/.openclaw/workspace/memory/config/dual-router.yaml")
    input("   修改后按回车继续...")
    
    # 重新加载
    print(f"\n3. 重新加载引擎...")
    engine = OptimizationEngine()  # 创建新实例
    print(f"   快速模式数量: {len(engine.fast_patterns)}")
    print(f"   ✅ 已加载最新配置")
    
    print("="*60)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "manual":
        # 手动演示模式
        manual_reload_demo()
    else:
        # 自动监听模式（需要watchdog）
        try:
            from watchdog.observers import Observer
            
            sys.path.insert(0, '/Users/sunhongliang/.openclaw/workspace/memory')
            from optimization_engine import OptimizationEngine
            
            config_dir = "/Users/sunhongliang/.openclaw/workspace/memory/config"
            start_hot_reload(OptimizationEngine, config_dir)
            
        except ImportError:
            print("请先安装watchdog: pip install watchdog")
            print("或使用手动模式: python hot_reload.py manual")
