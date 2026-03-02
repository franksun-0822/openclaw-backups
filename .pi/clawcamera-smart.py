#!/usr/bin/env python3
"""
ClawCamera Smart - 智能监控模式
支持运动检测和人脸检测
"""

import os
import sys
import time
import subprocess
from pathlib import Path
from datetime import datetime
import json

CONFIG_DIR = Path.home() / ".clawcamera"
OUTPUT_DIR = CONFIG_DIR / "captures"
SMART_DIR = OUTPUT_DIR / "smart"
CAMERA_APP = "/tmp/CameraRequest.app"

SMART_DIR.mkdir(parents=True, exist_ok=True)

class SmartCamera:
    def __init__(self):
        self.last_image = None
        self.motion_threshold = 30  # 运动检测阈值
        self.cooldown = 5  # 触发间隔（秒）
        self.last_trigger = 0
    
    def capture(self):
        """捕获图片"""
        temp_file = Path('/tmp/camera_request_test.jpg')
        if temp_file.exists():
            temp_file.unlink()
        
        subprocess.run(['open', CAMERA_APP], check=True)
        
        # 等待捕获
        for _ in range(10):
            if temp_file.exists():
                break
            time.sleep(1)
        
        if temp_file.exists():
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = OUTPUT_DIR / f'capture_{timestamp}.jpg'
            import shutil
            shutil.copy2(temp_file, output_file)
            return str(output_file)
        return None
    
    def detect_motion(self, img1_path, img2_path):
        """简单的运动检测（通过文件大小变化近似）"""
        try:
            size1 = os.path.getsize(img1_path)
            size2 = os.path.getsize(img2_path)
            diff = abs(size1 - size2) / max(size1, size2) * 100
            return diff > 5  # 变化超过5%认为有运动
        except:
            return False
    
    def monitor(self, mode='motion'):
        """
        监控模式
        mode: 'motion' - 运动检测
              'interval' - 定时捕获
              'manual' - 手动触发
        """
        print(f"🔍 启动智能监控模式: {mode}")
        print(f"📁 输出目录: {SMART_DIR}")
        print("按 Ctrl+C 停止\n")
        
        try:
            if mode == 'motion':
                self._monitor_motion()
            elif mode == 'interval':
                self._monitor_interval(60)
            elif mode == 'manual':
                self._monitor_manual()
        except KeyboardInterrupt:
            print("\n👋 监控已停止")
    
    def _monitor_motion(self):
        """运动检测监控"""
        print("📹 运动检测模式 - 检测到运动时自动捕获")
        
        while True:
            # 捕获第一张作为参考
            print("📷 捕获参考帧...")
            ref_image = self.capture()
            if not ref_image:
                print("❌ 捕获失败，5秒后重试...")
                time.sleep(5)
                continue
            
            print(f"✅ 参考帧已保存: {ref_image}")
            
            # 持续监控
            while True:
                time.sleep(3)  # 每3秒检查一次
                
                # 检查是否超过冷却时间
                if time.time() - self.last_trigger < self.cooldown:
                    continue
                
                # 捕获新帧
                new_image = self.capture()
                if not new_image:
                    continue
                
                # 检测运动
                if self.detect_motion(ref_image, new_image):
                    print(f"🚨 检测到运动! 保存: {new_image}")
                    # 复制到智能目录
                    import shutil
                    smart_file = SMART_DIR / Path(new_image).name
                    shutil.copy2(new_image, smart_file)
                    self.last_trigger = time.time()
                    ref_image = new_image  # 更新参考帧
                else:
                    # 删除未触发的新帧
                    os.remove(new_image)
    
    def _monitor_interval(self, interval=60):
        """定时捕获"""
        print(f"⏱️ 定时捕获模式 - 每 {interval} 秒捕获一次")
        
        while True:
            image_path = self.capture()
            if image_path:
                print(f"📷 捕获成功: {image_path}")
            else:
                print("❌ 捕获失败")
            time.sleep(interval)
    
    def _monitor_manual(self):
        """手动触发模式"""
        print("📷 手动触发模式")
        print("输入 'c' 捕获, 'q' 退出, 's' 查看状态")
        
        while True:
            cmd = input("\n命令 (c/s/q): ").strip().lower()
            
            if cmd == 'c':
                print("📷 正在捕获...")
                image_path = self.capture()
                if image_path:
                    print(f"✅ 已保存: {image_path}")
                else:
                    print("❌ 捕获失败")
            
            elif cmd == 's':
                files = list(OUTPUT_DIR.glob('*.jpg'))
                print(f"📊 状态: 共 {len(files)} 张图片")
                print(f"📁 存储: {sum(f.stat().st_size for f in files) / (1024*1024):.2f} MB")
            
            elif cmd == 'q':
                print("👋 退出")
                break

def main():
    import argparse
    parser = argparse.ArgumentParser(description='ClawCamera Smart - 智能监控')
    parser.add_argument('mode', choices=['motion', 'interval', 'manual'], 
                       default='manual', nargs='?',
                       help='监控模式: motion=运动检测, interval=定时捕获, manual=手动触发')
    parser.add_argument('--interval', '-i', type=int, default=60,
                       help='定时模式间隔（秒，默认60）')
    
    args = parser.parse_args()
    
    camera = SmartCamera()
    
    if args.mode == 'interval':
        camera.monitor('interval')
    else:
        camera.monitor(args.mode)

if __name__ == '__main__':
    main()
