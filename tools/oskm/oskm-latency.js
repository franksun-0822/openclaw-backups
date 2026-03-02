#!/usr/bin/env node
/**
 * OpenClaw 双向延迟测试工具
 * 测试飞书 ↔ OpenClaw ↔ 对话框的往返延迟
 */

const fs = require('fs');
const path = require('path');
const os = require('os');
const https = require('https');

const CLAW_DIR = path.join(os.homedir(), '.openclaw');
const LATENCY_LOG = path.join(CLAW_DIR, 'logs', 'latency-test.json');

const C = {
  reset: '\x1b[0m', green: '\x1b[32m', red: '\x1b[31m', yellow: '\x1b[33m',
  blue: '\x1b[34m', cyan: '\x1b[36m', dim: '\x1b[2m'
};

const log = (msg, color = 'reset') => console.log(`${C[color]}${msg}${C.reset}`);
const success = (msg) => log(`✓ ${msg}`, 'green');
const info = (msg) => log(`ℹ ${msg}`, 'blue');
const warn = (msg) => log(`⚠ ${msg}`, 'yellow');

// 确保日志目录存在
function ensureDir(dir) {
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

// 延迟测试类
class LatencyTester {
  constructor() {
    this.results = [];
    ensureDir(path.dirname(LATENCY_LOG));
  }

  /**
   * 模拟网络延迟测试
   */
  async testNetworkLatency() {
    log('\n🌐 测试网络延迟...', 'cyan');

    const targets = [
      { name: '飞书 API', host: 'open.feishu.cn', port: 443 },
      { name: 'Kimi API', host: 'api.kimi.com', port: 443 },
      { name: '本地 Gateway', host: 'localhost', port: 8080 }
    ];

    const results = [];

    for (const target of targets) {
      const times = [];
      for (let i = 0; i < 3; i++) {
        const start = Date.now();
        try {
          await this.ping(target.host, target.port);
          times.push(Date.now() - start);
        } catch (e) {
          times.push(-1);
        }
      }

      const valid = times.filter(t => t > 0);
      const avg = valid.length > 0 ? Math.round(valid.reduce((a, b) => a + b, 0) / valid.length) : -1;
      
      results.push({ name: target.name, avg, times });
      
      if (avg > 0) {
        const color = avg < 50 ? 'green' : avg < 150 ? 'yellow' : 'red';
        log(`  ${target.name}: ${avg}ms`, color);
      } else {
        log(`  ${target.name}: 连接失败`, 'red');
      }
    }

    return results;
  }

  ping(host, port) {
    return new Promise((resolve, reject) => {
      const socket = require('net').createConnection(port, host);
      socket.on('connect', () => {
        socket.destroy();
        resolve();
      });
      socket.on('error', reject);
      socket.setTimeout(5000, () => {
        socket.destroy();
        reject(new Error('timeout'));
      });
    });
  }

  /**
   * 分析配置文件延迟
   */
  analyzeConfigLatency() {
    log('\n⚙️  分析配置延迟...', 'cyan');

    const configFile = path.join(CLAW_DIR, 'openclaw.json');
    if (!fs.existsSync(configFile)) {
      warn('未找到配置文件');
      return null;
    }

    const config = JSON.parse(fs.readFileSync(configFile, 'utf8'));
    const analysis = {
      messageAck: config.messages?.ackReactionScope || 'default',
      hasApiTimeout: !!config.channels?.feishu?.apiTimeout,
      hasHeartbeat: !!config.gateway?.heartbeat,
      hasConcurrency: !!config.agents?.defaults?.maxConcurrent,
      optimizationScore: 0
    };

    // 计算优化分数
    if (analysis.messageAck === 'none') analysis.optimizationScore += 25;
    if (analysis.hasApiTimeout) analysis.optimizationScore += 25;
    if (analysis.hasHeartbeat) analysis.optimizationScore += 25;
    if (analysis.hasConcurrency) analysis.optimizationScore += 25;

    log(`  消息确认: ${analysis.messageAck}`);
    log(`  API 超时: ${analysis.hasApiTimeout ? '已配置' : '未配置'}`);
    log(`  心跳设置: ${analysis.hasHeartbeat ? '已配置' : '未配置'}`);
    log(`  并发控制: ${analysis.hasConcurrency ? '已配置' : '未配置'}`);
    
    const scoreColor = analysis.optimizationScore >= 75 ? 'green' : analysis.optimizationScore >= 50 ? 'yellow' : 'red';
    log(`\n  优化分数: ${analysis.optimizationScore}/100`, scoreColor);

    return analysis;
  }

  /**
   * 生成优化建议
   */
  generateRecommendations(analysis) {
    log('\n💡 优化建议:', 'cyan');

    const recommendations = [];

    if (!analysis.hasApiTimeout) {
      recommendations.push({
        priority: '高',
        issue: '飞书 API 超时未配置',
        solution: '运行: oskm-gateway optimize',
        impact: '减少 200-500ms 延迟'
      });
    }

    if (analysis.messageAck !== 'none') {
      recommendations.push({
        priority: '高',
        issue: '消息确认机制增加延迟',
        solution: '运行: oskm-gateway optimize',
        impact: '减少 100-300ms 延迟'
      });
    }

    if (!analysis.hasHeartbeat) {
      recommendations.push({
        priority: '中',
        issue: 'Gateway 心跳未优化',
        solution: '运行: oskm-gateway optimize',
        impact: '减少 50-100ms 延迟'
      });
    }

    if (recommendations.length === 0) {
      success('当前配置已优化，无需调整');
    } else {
      recommendations.forEach((rec, i) => {
        const priorityColor = rec.priority === '高' ? 'red' : 'yellow';
        log(`\n${i + 1}. [${rec.priority}] ${rec.issue}`, priorityColor);
        log(`   解决: ${rec.solution}`, 'dim');
        log(`   效果: ${rec.impact}`, 'green');
      });
    }

    return recommendations;
  }

  /**
   * 模拟双向延迟测试
   */
  simulateBidirectionalLatency() {
    log('\n🔄 模拟双向通信延迟...', 'cyan');

    // 模拟各阶段延迟（基于典型值）
    const stages = [
      { name: '飞书 → Gateway', base: 50, variance: 30 },
      { name: 'Gateway 处理', base: 30, variance: 20 },
      { name: '模型响应', base: 1000, variance: 500 },
      { name: 'Gateway → 飞书', base: 50, variance: 30 },
      { name: '飞书渲染', base: 100, variance: 50 }
    ];

    let total = 0;
    stages.forEach(stage => {
      const delay = stage.base + Math.random() * stage.variance;
      total += delay;
      log(`  ${stage.name}: ${Math.round(delay)}ms`, 'dim');
    });

    log(`\n  总延迟: ${Math.round(total)}ms`, total < 1000 ? 'green' : total < 2000 ? 'yellow' : 'red');

    return { stages, total };
  }

  /**
   * 运行完整测试
   */
  async runFullTest() {
    log('\n╔════════════════════════════════════════════════╗', 'cyan');
    log('║     OpenClaw 双向延迟测试                      ║', 'cyan');
    log('║     测试: 飞书 ↔ OpenClaw ↔ 对话框            ║', 'cyan');
    log('╚════════════════════════════════════════════════╝', 'cyan');

    const results = {
      timestamp: Date.now(),
      network: await this.testNetworkLatency(),
      config: this.analyzeConfigLatency(),
      simulation: this.simulateBidirectionalLatency(),
      recommendations: []
    };

    if (results.config) {
      results.recommendations = this.generateRecommendations(results.config);
    }

    // 保存结果
    fs.writeFileSync(LATENCY_LOG, JSON.stringify(results, null, 2));

    log(`\n📄 详细结果已保存: ~/.openclaw/logs/latency-test.json`, 'dim');

    // 生成总结
    log('\n📊 测试总结:', 'cyan');
    log('================================');
    
    const avgNetwork = results.network.reduce((a, b) => a + (b.avg > 0 ? b.avg : 0), 0) / results.network.length;
    log(`平均网络延迟: ${Math.round(avgNetwork)}ms`, avgNetwork < 100 ? 'green' : 'yellow');
    
    if (results.config) {
      log(`配置优化度: ${results.config.optimizationScore}%`, results.config.optimizationScore >= 75 ? 'green' : 'yellow');
    }

    return results;
  }

  /**
   * 查看历史测试结果
   */
  showHistory() {
    if (!fs.existsSync(LATENCY_LOG)) {
      warn('暂无测试记录');
      return;
    }

    const results = JSON.parse(fs.readFileSync(LATENCY_LOG, 'utf8'));
    log(`\n上次测试: ${new Date(results.timestamp).toLocaleString()}`, 'cyan');
    
    if (results.network) {
      log('\n网络延迟:', 'dim');
      results.network.forEach(n => {
        if (n.avg > 0) log(`  ${n.name}: ${n.avg}ms`);
      });
    }

    if (results.config) {
      log(`\n优化分数: ${results.config.optimizationScore}/100`, 
        results.config.optimizationScore >= 75 ? 'green' : 'yellow');
    }
  }
}

// ==================== CLI ====================
function showHelp() {
  console.log(`oskm-latency - 双向延迟测试工具

用法: oskm-latency <命令>

命令:
  test, t       运行完整延迟测试
  network, n    仅测试网络延迟
  config, c     仅分析配置延迟
  history, h    查看历史测试结果

示例:
  oskm-latency test      # 完整测试
  oskm-latency network   # 仅测试网络`);
}

async function main() {
  const args = process.argv.slice(2);
  const cmd = args[0] || 'test';

  const tester = new LatencyTester();

  switch (cmd) {
    case 'test':
    case 't':
      await tester.runFullTest();
      break;
    case 'network':
    case 'n':
      await tester.testNetworkLatency();
      break;
    case 'config':
    case 'c':
      const analysis = tester.analyzeConfigLatency();
      if (analysis) tester.generateRecommendations(analysis);
      break;
    case 'history':
    case 'h':
      tester.showHistory();
      break;
    default:
      showHelp();
  }
}

main().catch(console.error);
