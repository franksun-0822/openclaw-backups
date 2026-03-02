#!/usr/bin/env node
/**
 * OpenClaw Canvas 监控与刷新工具
 * 
 * 功能：
 * 1. 监控画框状态
 * 2. 自动刷新画框内容
 * 3. 强制同步画框信息
 * 4. 优化画框更新延迟
 */

const fs = require('fs');
const path = require('path');
const os = require('os');
const { execSync } = require('child_process');

const CLAW_DIR = path.join(os.homedir(), '.openclaw');
const CANVAS_STATE_FILE = path.join(CLAW_DIR, 'canvas-state.json');
const FORCE_REFRESH_FILE = path.join(CLAW_DIR, '.canvas-refresh');

// ANSI Colors
const C = {
  reset: '\x1b[0m', green: '\x1b[32m', red: '\x1b[31m', yellow: '\x1b[33m',
  blue: '\x1b[34m', cyan: '\x1b[36m', dim: '\x1b[2m'
};

const log = (msg, color = 'reset') => console.log(`${C[color]}${msg}${C.reset}`);
const success = (msg) => log(`✓ ${msg}`, 'green');
const info = (msg) => log(`ℹ ${msg}`, 'blue');
const warn = (msg) => log(`⚠ ${msg}`, 'yellow');

// ==================== Canvas 管理器 ====================
class CanvasManager {
  constructor() {
    this.ensureDirs();
  }

  ensureDirs() {
    if (!fs.existsSync(CLAW_DIR)) fs.mkdirSync(CLAW_DIR, { recursive: true });
  }

  /**
   * 强制刷新画框 - 创建触发文件
   */
  forceRefresh() {
    const timestamp = Date.now();
    fs.writeFileSync(FORCE_REFRESH_FILE, timestamp.toString());
    success(`画框刷新信号已发送 (${timestamp})`);
    
    // 同时更新状态文件
    this.updateState({ lastRefresh: timestamp, forceRefresh: true });
    
    return timestamp;
  }

  /**
   * 清理画框缓存
   */
  clearCache() {
    const cacheDirs = [
      path.join(CLAW_DIR, 'cache'),
      path.join(CLAW_DIR, 'canvas-cache'),
      path.join(os.tmpdir(), 'openclaw-canvas-*')
    ];
    
    let cleared = 0;
    cacheDirs.forEach(dir => {
      try {
        if (fs.existsSync(dir)) {
          if (dir.includes('*')) {
            execSync(`rm -rf ${dir}`);
          } else {
            fs.rmSync(dir, { recursive: true, force: true });
          }
          cleared++;
        }
      } catch (e) {
        // Ignore errors
      }
    });
    
    success(`已清理 ${cleared} 个缓存目录`);
  }

  /**
   * 更新画框状态
   */
  updateState(updates) {
    let state = {};
    if (fs.existsSync(CANVAS_STATE_FILE)) {
      try {
        state = JSON.parse(fs.readFileSync(CANVAS_STATE_FILE, 'utf8'));
      } catch (e) {}
    }
    
    state = { ...state, ...updates, lastUpdate: Date.now() };
    fs.writeFileSync(CANVAS_STATE_FILE, JSON.stringify(state, null, 2));
  }

  /**
   * 获取画框状态
   */
  getState() {
    if (!fs.existsSync(CANVAS_STATE_FILE)) return null;
    try {
      return JSON.parse(fs.readFileSync(CANVAS_STATE_FILE, 'utf8'));
    } catch (e) {
      return null;
    }
  }

  /**
   * 显示画框状态
   */
  status() {
    const state = this.getState();
    
    log('\n📊 画框状态', 'cyan');
    
    if (!state) {
      warn('暂无状态记录');
      return;
    }
    
    console.log(`  最后更新: ${state.lastUpdate ? new Date(state.lastUpdate).toLocaleString() : '无'}`);
    console.log(`  最后刷新: ${state.lastRefresh ? new Date(state.lastRefresh).toLocaleString() : '无'}`);
    console.log(`  强制刷新: ${state.forceRefresh ? '是' : '否'}`);
    
    // 检查刷新文件
    if (fs.existsSync(FORCE_REFRESH_FILE)) {
      const refreshTime = parseInt(fs.readFileSync(FORCE_REFRESH_FILE, 'utf8'));
      const age = Date.now() - refreshTime;
      console.log(`  刷新信号: ${(age / 1000).toFixed(1)}秒前`);
    }
  }

  /**
   * 优化画框性能
   */
  optimize() {
    log('\n🚀 优化画框性能...', 'cyan');
    
    // 1. 清理缓存
    this.clearCache();
    
    // 2. 重置状态
    this.updateState({ optimized: true, optimizeTime: Date.now() });
    
    // 3. 发送刷新信号
    this.forceRefresh();
    
    // 4. 创建性能标记
    const perfMarker = path.join(CLAW_DIR, '.canvas-optimized');
    fs.writeFileSync(perfMarker, Date.now().toString());
    
    success('画框优化完成');
    info('建议：定期运行 oskm-canvas optimize 保持最佳性能');
  }

  /**
   * 监控模式 - 持续监控画框状态
   */
  monitor(duration = 30) {
    log(`\n👁️  开始监控画框 (${duration}秒)...`, 'cyan');
    
    let updates = 0;
    const startTime = Date.now();
    
    const interval = setInterval(() => {
      const elapsed = (Date.now() - startTime) / 1000;
      
      if (elapsed >= duration) {
        clearInterval(interval);
        log(`\n监控结束，检测到 ${updates} 次更新`, 'green');
        return;
      }
      
      // 检查状态变化
      const state = this.getState();
      if (state && state.lastUpdate > startTime) {
        updates++;
        process.stdout.write('.');
      }
    }, 1000);
  }

  /**
   * 重置画框
   */
  reset() {
    log('\n🔄 重置画框...', 'cyan');
    
    // 清理所有相关文件
    const files = [
      CANVAS_STATE_FILE,
      FORCE_REFRESH_FILE,
      path.join(CLAW_DIR, '.canvas-optimized')
    ];
    
    files.forEach(f => {
      if (fs.existsSync(f)) {
        fs.unlinkSync(f);
      }
    });
    
    this.clearCache();
    
    success('画框已重置');
    info('请重新初始化画框连接');
  }
}

// ==================== CLI ====================
function showHelp() {
  console.log(`oskm-canvas - 画框管理工具

用法: oskm-canvas <命令> [选项]

命令:
  refresh           强制刷新画框
  status            显示画框状态
  optimize          优化画框性能
  monitor [秒数]     监控画框更新 (默认30秒)
  reset             重置画框
  clear-cache       清理画框缓存

示例:
  oskm-canvas refresh           # 立即刷新
  oskm-canvas optimize          # 全面优化
  oskm-canvas monitor 60        # 监控60秒`);
}

function main() {
  const args = process.argv.slice(2);
  const command = args[0];
  const manager = new CanvasManager();

  switch (command) {
    case 'refresh':
    case 'r':
      manager.forceRefresh();
      break;
      
    case 'status':
    case 's':
      manager.status();
      break;
      
    case 'optimize':
    case 'o':
      manager.optimize();
      break;
      
    case 'monitor':
    case 'm':
      const duration = parseInt(args[1]) || 30;
      manager.monitor(duration);
      break;
      
    case 'reset':
      manager.reset();
      break;
      
    case 'clear-cache':
    case 'clean':
      manager.clearCache();
      break;
      
    case 'help':
    case '-h':
    default:
      showHelp();
      break;
  }
}

main();
