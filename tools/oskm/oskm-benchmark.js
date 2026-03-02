#!/usr/bin/env node
/**
 * OpenClaw 响应速度测试工具
 * 测试工具响应速度并生成优化建议
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');

const C = {
  reset: '\x1b[0m', green: '\x1b[32m', red: '\x1b[31m', yellow: '\x1b[33m',
  blue: '\x1b[34m', cyan: '\x1b[36m', dim: '\x1b[2m'
};

const log = (msg, color = 'reset') => console.log(`${C[color]}${msg}${C.reset}`);

// 测试结果存储
const RESULTS_FILE = path.join(os.homedir(), '.openclaw', 'benchmark-results.json');

function measure(command, name) {
  const start = Date.now();
  try {
    execSync(command, { stdio: 'pipe', timeout: 30000 });
    return Date.now() - start;
  } catch (e) {
    return -1;
  }
}

function benchmark() {
  log('\n⚡ OpenClaw 响应速度测试', 'cyan');
  log('========================\n', 'dim');
  
  const tests = [
    { name: 'oskm list (标准版)', cmd: 'oskm list --quiet 2>/dev/null || true' },
    { name: 'oskm-fast list (优化版)', cmd: 'oskm-fast list --quiet --fast 2>/dev/null || true' },
    { name: 'oskm agents (标准版)', cmd: 'oskm agents 2>/dev/null || true' },
    { name: 'oskm-fast agents (优化版)', cmd: 'oskm-fast agents --fast --quiet 2>/dev/null || true' },
    { name: '系统命令 (which)', cmd: 'which node' },
  ];
  
  const results = [];
  
  tests.forEach((test, i) => {
    process.stdout.write(`测试 ${i + 1}/${tests.length}: ${test.name} ... `);
    
    // 预热
    try { execSync(test.cmd, { stdio: 'pipe' }); } catch (e) {}
    
    // 正式测试（3次取平均）
    const times = [];
    for (let j = 0; j < 3; j++) {
      const t = measure(test.cmd, test.name);
      if (t > 0) times.push(t);
    }
    
    const avg = times.length > 0 ? Math.round(times.reduce((a, b) => a + b, 0) / times.length) : -1;
    results.push({ name: test.name, avg, times });
    
    if (avg > 0) {
      const color = avg < 100 ? 'green' : avg < 500 ? 'yellow' : 'red';
      log(`${avg}ms`, color);
    } else {
      log('失败', 'red');
    }
  });
  
  // 分析结果
  log('\n📊 测试结果分析', 'cyan');
  log('================\n', 'dim');
  
  const standardList = results.find(r => r.name.includes('oskm list'));
  const fastList = results.find(r => r.name.includes('oskm-fast list'));
  
  if (standardList && fastList && standardList.avg > 0 && fastList.avg > 0) {
    const improvement = ((standardList.avg - fastList.avg) / standardList.avg * 100).toFixed(1);
    log(`列表操作优化: ${improvement}% 速度提升`, 'green');
  }
  
  const standardAgents = results.find(r => r.name.includes('oskm agents') && !r.name.includes('fast'));
  const fastAgents = results.find(r => r.name.includes('oskm-fast agents'));
  
  if (standardAgents && fastAgents && standardAgents.avg > 0 && fastAgents.avg > 0) {
    const improvement = ((standardAgents.avg - fastAgents.avg) / standardAgents.avg * 100).toFixed(1);
    log(`Agent 检测优化: ${improvement}% 速度提升`, 'green');
  }
  
  // 保存结果
  fs.writeFileSync(RESULTS_FILE, JSON.stringify({
    timestamp: Date.now(),
    results
  }, null, 2));
  
  log(`\n💡 详细结果已保存: ~/.openclaw/benchmark-results.json`, 'dim');
  
  return results;
}

function optimize() {
  log('\n🚀 执行性能优化...', 'cyan');
  
  const optimizations = [
    { name: '清理缓存', cmd: 'oskm-canvas clear-cache 2>/dev/null || rm -rf ~/.openclaw/cache/* 2>/dev/null || true' },
    { name: '重置画框状态', cmd: 'oskm-canvas refresh 2>/dev/null || true' },
    { name: '优化系统设置', cmd: 'ulimit -n 65536 2>/dev/null || true' },
  ];
  
  optimizations.forEach(opt => {
    process.stdout.write(`${opt.name} ... `);
    try {
      execSync(opt.cmd, { stdio: 'pipe' });
      log('完成', 'green');
    } catch (e) {
      log('跳过', 'yellow');
    }
  });
  
  log('\n✅ 优化完成！建议重新运行测试对比效果。', 'green');
}

function showHelp() {
  console.log(`oskm-benchmark - 响应速度测试工具

用法: oskm-benchmark <命令>

命令:
  test, t     运行响应速度测试
  optimize, o 执行性能优化
  both, b     先优化再测试（推荐）
  results, r  查看上次测试结果

示例:
  oskm-benchmark both    # 优化后测试（最准确）
  oskm-benchmark test    # 仅测试当前性能`);
}

function main() {
  const args = process.argv.slice(2);
  const cmd = args[0] || 'test';
  
  switch (cmd) {
    case 'test':
    case 't':
      benchmark();
      break;
    case 'optimize':
    case 'o':
      optimize();
      break;
    case 'both':
    case 'b':
      optimize();
      log('\n' + '='.repeat(50) + '\n', 'dim');
      benchmark();
      break;
    case 'results':
    case 'r':
      if (fs.existsSync(RESULTS_FILE)) {
        const data = JSON.parse(fs.readFileSync(RESULTS_FILE, 'utf8'));
        log(`\n上次测试时间: ${new Date(data.timestamp).toLocaleString()}`, 'cyan');
        log(JSON.stringify(data.results, null, 2));
      } else {
        log('暂无测试记录', 'yellow');
      }
      break;
    default:
      showHelp();
  }
}

main();
