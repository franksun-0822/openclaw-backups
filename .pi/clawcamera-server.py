#!/usr/bin/env python3
"""
ClawCamera Server - 摄像头自动化服务器
提供 Web API 和界面
"""

import os
import sys
import json
import time
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import mimetypes

# 配置
CONFIG_DIR = Path.home() / ".clawcamera"
OUTPUT_DIR = CONFIG_DIR / "captures"
TIMELAPSE_DIR = CONFIG_DIR / "timelapse"
LOG_FILE = CONFIG_DIR / "server.log"
PID_FILE = CONFIG_DIR / "server.pid"
CAMERA_APP = "/tmp/CameraRequest.app"
PORT = 8768

# 创建目录
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
TIMELAPSE_DIR.mkdir(parents=True, exist_ok=True)

# 守护进程状态
daemon_running = False
daemon_thread = None

class CameraAPI(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] {args[0]}")
    
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        
        if path == '/':
            self.serve_file('/Users/sunhongliang/.openclaw/workspace/.pi/clawcamera-web.html')
        elif path == '/api/gallery':
            self.serve_gallery()
        elif path == '/api/status':
            self.serve_status()
        elif path.startswith('/captures/'):
            self.serve_capture_file(path[9:])
        else:
            self.send_error(404)
    
    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        
        if path == '/api/capture':
            self.handle_capture()
        elif path == '/api/daemon/start':
            self.handle_daemon_start()
        elif path == '/api/daemon/stop':
            self.handle_daemon_stop()
        elif path == '/api/cleanup':
            self.handle_cleanup()
        else:
            self.send_error(404)
    
    def serve_file(self, filepath):
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            content_type, _ = mimetypes.guess_type(filepath)
            content_type = content_type or 'text/html'
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404)
    
    def serve_capture_file(self, filename):
        filepath = OUTPUT_DIR / filename
        if filepath.exists():
            with open(filepath, 'rb') as f:
                content = f.read()
            content_type, _ = mimetypes.guess_type(str(filepath))
            self.send_response(200)
            self.send_header('Content-Type', content_type or 'image/jpeg')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404)
    
    def serve_gallery(self):
        images = []
        for f in sorted(OUTPUT_DIR.glob('*.jpg'), key=lambda x: x.stat().st_mtime, reverse=True)[:50]:
            stat = f.stat()
            images.append({
                'name': f.name,
                'path': f'/captures/{f.name}',
                'size': f'{stat.st_size // 1024}KB',
                'date': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
            })
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(images).encode())
    
    def serve_status(self):
        status = {
            'daemon_running': daemon_running,
            'capture_count': len(list(OUTPUT_DIR.glob('*.jpg'))),
            'storage_used': sum(f.stat().st_size for f in OUTPUT_DIR.glob('*.jpg')) // (1024*1024)
        }
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(status).encode())
    
    def handle_capture(self):
        result = capture_image()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())
    
    def handle_daemon_start(self):
        global daemon_running, daemon_thread
        if not daemon_running:
            daemon_running = True
            daemon_thread = threading.Thread(target=daemon_worker, daemon=True)
            daemon_thread.start()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'success': True}).encode())
    
    def handle_daemon_stop(self):
        global daemon_running
        daemon_running = False
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'success': True}).encode())
    
    def handle_cleanup(self):
        cleanup_old_files()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'success': True}).encode())

def capture_image():
    """捕获单张图片"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = OUTPUT_DIR / f'capture_{timestamp}.jpg'
    temp_file = Path('/tmp/camera_request_test.jpg')
    
    try:
        # 删除旧的临时文件
        if temp_file.exists():
            temp_file.unlink()
        
        # 启动 CameraRequest 应用
        subprocess.run(['open', CAMERA_APP], check=True)
        
        # 等待捕获完成
        timeout = 10
        for _ in range(timeout):
            if temp_file.exists():
                break
            time.sleep(1)
        
        if temp_file.exists():
            # 复制到输出目录
            import shutil
            shutil.copy2(temp_file, output_file)
            return {
                'success': True,
                'filename': output_file.name,
                'path': f'/captures/{output_file.name}'
            }
        else:
            return {'success': False, 'error': 'Capture timeout'}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}

def daemon_worker():
    """守护进程工作线程"""
    interval = 300  # 5分钟
    while daemon_running:
        try:
            capture_image()
            time.sleep(interval)
        except Exception as e:
            print(f"Daemon error: {e}")
            time.sleep(10)

def cleanup_old_files(days=7):
    """清理旧文件"""
    import shutil
    cutoff = time.time() - (days * 24 * 60 * 60)
    
    # 清理捕获的图片
    for f in OUTPUT_DIR.glob('*.jpg'):
        if f.stat().st_mtime < cutoff:
            f.unlink()
    
    # 清理延时摄影文件夹
    for d in TIMELAPSE_DIR.iterdir():
        if d.is_dir() and d.stat().st_mtime < cutoff:
            shutil.rmtree(d)

def main():
    # 创建 Web 界面 HTML 文件
    html_content = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ClawCamera Web</title>
    <style>
        body { font-family: -apple-system, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #1a1a1a; color: #fff; }
        h1 { color: #4CAF50; }
        .controls { background: #2a2a2a; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        button { background: #4CAF50; color: white; border: none; padding: 12px 24px; margin: 5px; border-radius: 5px; cursor: pointer; font-size: 16px; }
        button:hover { background: #45a049; }
        .status { display: inline-block; padding: 5px 15px; border-radius: 20px; margin-left: 10px; }
        .status.active { background: #4CAF50; }
        .status.inactive { background: #f44336; }
        .gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 15px; }
        .image-card { background: #2a2a2a; border-radius: 10px; overflow: hidden; }
        .image-card img { width: 100%; height: 150px; object-fit: cover; cursor: pointer; }
        .image-info { padding: 10px; font-size: 12px; color: #aaa; }
        .preview { background: #2a2a2a; border-radius: 10px; padding: 20px; margin-bottom: 20px; text-align: center; }
        .preview img { max-width: 100%; max-height: 400px; border-radius: 5px; }
        .log { background: #0a0a0a; padding: 15px; border-radius: 5px; font-family: monospace; font-size: 12px; max-height: 200px; overflow-y: auto; }
    </style>
</head>
<body>
    <h1>📸 ClawCamera Web</h1>
    <div class="controls">
        <h3>控制面板</h3>
        <button onclick="capture()">📷 立即捕获</button>
        <button onclick="toggleDaemon()" id="daemonBtn">⏱️ 启动守护进程</button>
        <button onclick="refreshGallery()">🔄 刷新图库</button>
        <button onclick="cleanup()">🗑️ 清理旧文件</button>
        <span id="daemonStatus" class="status inactive">已停止</span>
    </div>
    <div class="preview" id="preview"><p>点击"立即捕获"查看预览</p></div>
    <h3>图片库</h3>
    <div class="gallery" id="gallery"></div>
    <div class="log" id="log"><div>系统就绪...</div></div>
    <script>
        let daemonRunning = false;
        function log(msg) { const el = document.getElementById('log'); el.innerHTML += `<div>[${new Date().toLocaleTimeString()}] ${msg}</div>`; el.scrollTop = el.scrollHeight; }
        async function capture() { log('正在捕获...'); try { const r = await fetch('/api/capture', {method: 'POST'}); const d = await r.json(); if (d.success) { log('✅ 成功'); showPreview(d.path); refreshGallery(); } else { log('❌ 失败: ' + d.error); } } catch (e) { log('❌ 错误: ' + e.message); } }
        function showPreview(p) { document.getElementById('preview').innerHTML = `<img src="${p}?t=${Date.now()}">`; }
        async function toggleDaemon() { const b = document.getElementById('daemonBtn'), s = document.getElementById('daemonStatus'); if (daemonRunning) { await fetch('/api/daemon/stop', {method: 'POST'}); daemonRunning = false; b.textContent = '⏱️ 启动守护进程'; s.textContent = '已停止'; s.className = 'status inactive'; log('守护进程已停止'); } else { await fetch('/api/daemon/start', {method: 'POST'}); daemonRunning = true; b.textContent = '⏹️ 停止守护进程'; s.textContent = '运行中'; s.className = 'status active'; log('守护进程已启动'); } }
        async function refreshGallery() { log('刷新图库...'); try { const r = await fetch('/api/gallery'); const imgs = await r.json(); document.getElementById('gallery').innerHTML = imgs.map(i => `<div class="image-card"><img src="${i.path}" onclick="showPreview('${i.path}')"><div class="image-info">${i.name}<br>${i.size}</div></div>`).join(''); log(`✅ 已加载 ${imgs.length} 张`); } catch (e) { log('❌ 失败'); } }
        async function cleanup() { log('清理中...'); await fetch('/api/cleanup', {method: 'POST'}); log('✅ 完成'); refreshGallery(); }
        refreshGallery();
        setInterval(refreshGallery, 30000);
    </script>
</body>
</html>'''
    
    html_path = Path('/Users/sunhongliang/.openclaw/workspace/.pi/clawcamera-web.html')
    with open(html_path, 'w') as f:
        f.write(html_content)
    
    # 启动服务器
    server = HTTPServer(('0.0.0.0', PORT), CameraAPI)
    print(f"🚀 ClawCamera Server 启动于 http://localhost:{PORT}")
    print(f"📸 输出目录: {OUTPUT_DIR}")
    print("按 Ctrl+C 停止")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
        sys.exit(0)

if __name__ == '__main__':
    main()
