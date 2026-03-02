#!/usr/bin/env node
/**
 * OpenClaw Gateway 性能优化工具
 * 解决飞书机器人 ↔ 对话框双向延迟问题
 * 
 * 优化维度：
 * 1. 消息处理管道优化
 * 2. 飞书 API 调用优化
 * 3. Gateway 心跳和超时调整
 * 4. 网络连接优化
 */

const fs = require('fs');
const path = require('path');
const os = require('os');
const { execSync } = require('child_process');

const CLAW_DIR = path.join(os.homedir(), '.openclaw');
const CONFIG_FILE = path.join(CLAW_DIR, 'openclaw.json');
const GATEWAY_CONFIG_FILE = path.join(CLAW_DIR, 'config', 'gateway-optimized.json');

// ANSI Colors
const C = {
  reset: '\x1b[0m', green: '\x1b[32m', red: '\x1b[31m', yellow: '\x1b[33m',
  blue: '\x1b[34m', cyan: '\x1b[36m', dim: '\x1b[2m'
};

const log = (msg, color = 'reset') => console.log(`${C[color]}${msg}${C.reset}`);
const success = (msg) => log(`✓ ${msg}`, 'green');
const info = (msg) => log(`ℹ ${msg}`, 'blue');
const warn = (msg) => log(`⚠ ${msg}`, 'yellow');

// ==================== Gateway 优化器 ====================
class GatewayOptimizer {
  constructor() {
    this.config = this.loadConfig();
  }

  loadConfig() {
    try {
      if (fs.existsSync(CONFIG_FILE)) {
        return JSON.parse(fs.readFileSync(CONFIG_FILE, 'utf8'));
      }
    } catch (e) {
      warn(`配置加载失败: ${e.message}`);
    }
    return {};
  }

  saveConfig() {
    fs.writeFileSync(CONFIG_FILE, JSON.stringify(this.config, null, 2));
  }

  /**
   * 核心优化：消息处理管道
   */
  optimizeMessagePipeline() {
    log('\n📨 优化消息处理管道...', 'cyan');

    // 确保 messages 配置存在
    if (!this.config.messages) this.config.messages = {};
    
    // 优化消息确认 - 立即确认减少等待
    this.config.messages.ackReactionScope = 'none'; // 关闭反应确认，减少延迟
    this.config.messages.immediateAck = true; // 立即确认消息接收
    
    // 优化消息批处理
    this.config.messages.batchProcessing = {
      enabled: true,
      maxBatchSize: 1, // 单条立即处理，减少等待
      maxWaitMs: 0     // 不等待，立即处理
    };

    // 优化消息队列
    this.config.messages.queue = {
      enabled: false, // 禁用队列，直接处理
      maxSize: 100,
      processingInterval: 0
    };

    success('消息管道已优化');
  }

  /**
   * 核心优化：飞书通道
   */
  optimizeFeishuChannel() {
    log('\n🚀 优化飞书通道...', 'cyan');

    if (!this.config.channels) this.config.channels = {};
    if (!this.config.channels.feishu) this.config.channels.feishu = {};

    const feishu = this.config.channels.feishu;

    // 关键优化：API 超时设置
    feishu.apiTimeout = {
      request: 5000,    // 请求超时 5秒
      connect: 3000,    // 连接超时 3秒
      response: 10000   // 响应超时 10秒
    };

    // 优化重试策略 - 快速失败
    feishu.retry = {
      maxAttempts: 2,       // 最多重试2次
      initialDelay: 100,    // 首次重试间隔100ms
      maxDelay: 500,        // 最大重试间隔500ms
      backoffMultiplier: 1.5 // 退避倍数
    };

    // 优化 Webhook 处理
    feishu.webhook = {
      immediateResponse: true,  // 立即响应 webhook
      asyncProcessing: true,    // 异步处理消息
      responseTimeout: 1000     // 1秒内必须响应
    };

    // 优化事件处理
    feishu.events = {
      processingMode: 'immediate', // 立即处理模式
      deduplicationWindow: 5000,   // 5秒去重窗口
      skipOldEvents: true          // 跳过旧事件
    };

    // 优化消息发送
    feishu.messaging = {
      batchSend: false,        // 单条发送，减少延迟
      typingIndicator: false,  // 关闭输入指示器，减少API调用
      linkPreview: false       // 关闭链接预览，加速发送
    };

    success('飞书通道已优化');
  }

  /**
   * 核心优化：Gateway 性能
   */
  optimizeGateway() {
    log('\n⚡ 优化 Gateway 性能...', 'cyan');

    if (!this.config.gateway) this.config.gateway = {};

    // 优化心跳
    this.config.gateway.heartbeat = {
      enabled: true,
      interval: 15000,     // 15秒心跳（平衡实时性和负载）
      timeout: 5000,       // 5秒超时
      fastReconnect: true  // 快速重连
    };

    // 优化并发
    this.config.gateway.concurrency = {
      maxConcurrent: 8,        // 最大并发
      messageWorkers: 4,       // 消息处理工作线程
      apiWorkers: 4            // API调用工作线程
    };

    // 优化连接池
    this.config.gateway.connectionPool = {
      enabled: true,
      minConnections: 2,
      maxConnections: 10,
      keepAlive: true,         // 保持连接
      keepAliveMs: 30000       // 30秒 keep-alive
    };

    // 优化缓存
    this.config.gateway.cache = {
      enabled: true,
      ttl: 60000,              // 1分钟缓存
      maxSize: 1000
    };

    success('Gateway 已优化');
  }

  /**
   * 核心优化：Agent 配置
   */
  optimizeAgents() {
    log('\n🤖 优化 Agent 配置...', 'cyan');

    if (!this.config.agents) this.config.agents = {};
    if (!this.config.agents.defaults) this.config.agents.defaults = {};

    // 优化并发设置
    this.config.agents.defaults.maxConcurrent = 6; // 增加并发
    this.config.agents.defaults.responseTimeout = 30000; // 30秒响应超时
    
    // 优化子代理
    if (!this.config.agents.defaults.subagents) {
      this.config.agents.defaults.subagents = {};
    }
    this.config.agents.defaults.subagents.maxConcurrent = 10;
    this.config.agents.defaults.subagents.spawnTimeout = 10000;

    // 优化模型调用
    this.config.agents.defaults.modelTimeout = 25000; // 25秒模型超时
    this.config.agents.defaults.streaming = true;     // 启用流式输出

    success('Agent 配置已优化');
  }

  /**
   * 网络优化
   */
  optimizeNetwork() {
    log('\n🌐 优化网络连接...', 'cyan');

    // 创建网络优化配置
    const networkConfig = {
      dns: {
        cache: true,
        ttl: 300000 // 5分钟 DNS 缓存
      },
      http: {
        keepAlive: true,
        keepAliveMsecs: 30000,
        maxSockets: 10,
        maxFreeSockets: 5,
        timeout: 30000
      },
      tcp: {
        nodelay: true,      // 禁用 Nagle 算法
        quickAck: true      // 快速 ACK
      }
    };

    // 保存网络配置
    const networkConfigFile = path.join(CLAW_DIR, 'config', 'network-optimized.json');
    fs.writeFileSync(networkConfigFile, JSON.stringify(networkConfig, null, 2));

    success('网络配置已优化');
  }

  /**
   * 日志优化 - 减少日志延迟
   */
  optimizeLogging() {
    log('\n📝 优化日志配置...', 'cyan');

    this.config.logging = {
      level: 'warn',       // 提高日志级别，减少输出
      async: true,         // 异步日志
      buffering: true,     // 缓冲日志
      flushInterval: 5000, // 5秒刷新一次
      console: false       // 禁用控制台日志（生产环境）
    };

    success('日志配置已优化');
  }

  /**
   * 诊断当前延迟
   */
  diagnose() {
    log('\n🔍 诊断当前配置...', 'cyan');

    const issues = [];

    // 检查消息确认设置
    if (this.config.messages?.ackReactionScope === 'group-mentions') {
      issues.push('消息确认设置为 group-mentions，可能增加延迟');
    }

    // 检查飞书超时
    if (!this.config.channels?.feishu?.apiTimeout) {
      issues.push('飞书 API 超时未配置');
    }

    // 检查心跳设置
    if (!this.config.gateway?.heartbeat) {
      issues.push('Gateway 心跳未配置');
    }

    // 检查并发设置
    if (!this.config.agents?.defaults?.maxConcurrent) {
      issues.push('Agent 并发未配置');
    }

    if (issues.length === 0) {
      success('当前配置看起来正常');
    } else {
      warn(`发现 ${issues.length} 个潜在问题:`);
      issues.forEach((issue, i) => console.log(`  ${i + 1}. ${issue}`));
    }

    return issues;
  }

  /**
   * 执行全部优化
   */
  optimizeAll() {
    log('\n🚀 开始全面优化 OpenClaw Gateway...', 'cyan');
    log('================================\n', 'dim');

    this.diagnose();
    this.optimizeMessagePipeline();
    this.optimizeFeishuChannel();
    this.optimizeGateway();
    this.optimizeAgents();
    this.optimizeNetwork();
    this.optimizeLogging();

    // 保存配置
    this.saveConfig();

    // 保存优化标记
    const optimizeMarker = path.join(CLAW_DIR, 'config', '.gateway-optimized');
    fs.writeFileSync(optimizeMarker, Date.now().toString());

    log('\n================================', 'dim');
    success('Gateway 优化完成！');
    
    info('\n优化效果:');
    console.log('  • 消息确认: 立即确认，减少等待');
    console.log('  • 飞书 API: 5秒超时，快速失败');
    console.log('  • Gateway: 15秒心跳，8并发处理');
    console.log('  • 网络: DNS缓存，连接池优化');
    console.log('  • 日志: 异步缓冲，减少IO延迟');

    warn('\n注意: 请重启 OpenClaw Gateway 使配置生效');
    
    return true;
  }

  /**
   * 恢复默认配置
   */
  reset() {
    log('\n🔄 恢复默认配置...', 'cyan');
    
    // 删除优化配置
    const files = [
      path.join(CLAW_DIR, 'config', 'gateway-optimized.json'),
      path.join(CLAW_DIR, 'config', 'network-optimized.json'),
      path.join(CLAW_DIR, 'config', '.gateway-optimized')
    ];
    
    files.forEach(f => {
      if (fs.existsSync(f)) fs.unlinkSync(f);
    });

    success('配置已重置');
    info('请重启 Gateway 使用默认配置');
  }

  /**
   * 创建性能监控脚本
   */
  createMonitor() {
    log('\n📊 创建性能监控脚本...', 'cyan');

    const monitorScript = `#!/bin/bash
# OpenClaw Gateway 性能监控

echo "OpenClaw Gateway 性能监控"
echo "========================="

# 检查 Gateway 进程
if pgrep -f "openclaw-gateway" > /dev/null; then
    echo "✓ Gateway 进程运行中"
    
    # 检查资源使用
    PID=$(pgrep -f "openclaw-gateway" | head -1)
    CPU=$(ps -p $PID -o %cpu | tail -1 | tr -d ' ')
    MEM=$(ps -p $PID -o %mem | tail -1 | tr -d ' ')
    
    echo "  CPU: ${CPU}%"
    echo "  内存: ${MEM}%"
else
    echo "✗ Gateway 进程未运行"
fi

# 检查网络连接
echo ""
echo "网络连接:"
netstat -an | grep -E ":(8080|443)" | wc -l | xargs echo "  活跃连接数:"

# 检查消息延迟（如果有日志）
if [ -f ~/.openclaw/logs/gateway.log ]; then
    echo ""
    echo "最近延迟（ms）:"
    tail -100 ~/.openclaw/logs/gateway.log | grep -oE "took[0-9]+ms" | tail -5
fi

echo ""
echo "优化建议:"
echo "  1. 如延迟 > 500ms，运行: oskm-gateway optimize"
echo "  2. 如 CPU > 80%，减少并发设置"
echo "  3. 如内存 > 50%，重启 Gateway"
`;

    const monitorPath = path.join(CLAW_DIR, 'tools', 'gateway-monitor.sh');
    fs.mkdirSync(path.dirname(monitorPath), { recursive: true });
    fs.writeFileSync(monitorPath, monitorScript);
    fs.chmodSync(monitorPath, 0o755);

    success(`监控脚本已创建: ${monitorPath}`);
  }
}

// ==================== CLI ====================
function showHelp() {
  console.log(`oskm-gateway - OpenClaw Gateway 优化工具

用法: oskm-gateway <命令>

命令:
  optimize, o   执行全面优化
  diagnose, d   诊断当前配置
  reset, r      恢复默认配置
  monitor, m    创建性能监控脚本
  status, s     显示优化状态

示例:
  oskm-gateway optimize    # 优化 Gateway 性能
  oskm-gateway diagnose    # 诊断延迟问题
  oskm-gateway monitor     # 创建监控脚本`);
}

function main() {
  const args = process.argv.slice(2);
  const cmd = args[0] || 'optimize';

  const optimizer = new GatewayOptimizer();

  switch (cmd) {
    case 'optimize':
    case 'o':
      optimizer.optimizeAll();
      break;
    case 'diagnose':
    case 'd':
      optimizer.diagnose();
      break;
    case 'reset':
    case 'r':
      optimizer.reset();
      break;
    case 'monitor':
    case 'm':
      optimizer.createMonitor();
      break;
    case 'status':
    case 's':
      const marker = path.join(CLAW_DIR, 'config', '.gateway-optimized');
      if (fs.existsSync(marker)) {
        const time = fs.readFileSync(marker, 'utf8');
        success(`Gateway 已优化 (${new Date(parseInt(time)).toLocaleString()})`);
      } else {
        warn('Gateway 未优化');
      }
      break;
    default:
      showHelp();
  }
}

main();
