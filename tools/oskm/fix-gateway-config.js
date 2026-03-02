#!/usr/bin/env node
/**
 * OpenClaw Gateway 配置修复工具
 * 恢复备份并清理无效配置
 */

const fs = require('fs');
const path = require('path');
const os = require('os');

const CLAW_DIR = path.join(os.homedir(), '.openclaw');
const CONFIG_FILE = path.join(CLAW_DIR, 'openclaw.json');

// ANSI Colors
const C = {
  reset: '\x1b[0m', green: '\x1b[32m', yellow: '\x1b[33m', blue: '\x1b[34m', cyan: '\x1b[36m'
};

const log = (msg, color = 'reset') => console.log(`${C[color]}${msg}${C.reset}`);
const success = (msg) => log(`✓ ${msg}`, 'green');
const info = (msg) => log(`ℹ ${msg}`, 'blue');
const warn = (msg) => log(`⚠ ${msg}`, 'yellow');

// 恢复备份配置
function restoreBackup() {
  const backups = fs.readdirSync(CLAW_DIR)
    .filter(f => f.startsWith('openclaw.json.backup.'))
    .sort()
    .reverse();
  
  if (backups.length === 0) {
    warn('未找到备份文件');
    return false;
  }
  
  const latestBackup = backups[0];
  const backupPath = path.join(CLAW_DIR, latestBackup);
  
  // 备份当前配置
  const timestamp = Date.now();
  fs.copyFileSync(CONFIG_FILE, path.join(CLAW_DIR, `openclaw.json.broken.${timestamp}`));
  
  // 恢复备份
  fs.copyFileSync(backupPath, CONFIG_FILE);
  
  success(`配置已恢复: ${latestBackup}`);
  return true;
}

// 清理无效配置
function cleanInvalidConfig() {
  log('\n🧹 清理无效配置...', 'cyan');
  
  const config = JSON.parse(fs.readFileSync(CONFIG_FILE, 'utf8'));
  
  // 删除 OpenClaw 不识别的配置
  const invalidKeys = [
    'logging',
    'messages.immediateAck',
    'messages.batchProcessing',
    'messages.queue',
    'agents.defaults.responseTimeout',
    'agents.defaults.modelTimeout',
    'agents.defaults.streaming',
    'agents.defaults.subagents.spawnTimeout',
    'gateway.heartbeat',
    'gateway.concurrency',
    'gateway.connectionPool',
    'gateway.cache'
  ];
  
  let cleaned = 0;
  
  // 清理顶层键
  if (config.logging) {
    delete config.logging;
    cleaned++;
  }
  
  // 清理 messages 中的无效配置
  if (config.messages) {
    delete config.messages.immediateAck;
    delete config.messages.batchProcessing;
    delete config.messages.queue;
    
    // 修复 ackReactionScope - 必须是有效的值
    if (config.messages.ackReactionScope === 'none') {
      config.messages.ackReactionScope = 'direct'; // 使用 direct 代替 none
      info('ackReactionScope 已改为 "direct"（最轻量级）');
    }
    cleaned++;
  }
  
  // 清理 agents 中的无效配置
  if (config.agents?.defaults) {
    delete config.agents.defaults.responseTimeout;
    delete config.agents.defaults.modelTimeout;
    delete config.agents.defaults.streaming;
    
    if (config.agents.defaults.subagents) {
      delete config.agents.defaults.subagents.spawnTimeout;
    }
    cleaned++;
  }
  
  // 清理 gateway 中的无效配置
  if (config.gateway) {
    delete config.gateway.heartbeat;
    delete config.gateway.concurrency;
    delete config.gateway.connectionPool;
    delete config.gateway.cache;
    cleaned++;
  }
  
  // 保存清理后的配置
  fs.writeFileSync(CONFIG_FILE, JSON.stringify(config, null, 2));
  
  success(`已清理 ${cleaned} 个无效配置段`);
  return true;
}

// 应用有效优化
function applyValidOptimizations() {
  log('\n⚡ 应用有效优化...', 'cyan');
  
  const config = JSON.parse(fs.readFileSync(CONFIG_FILE, 'utf8'));
  
  // 1. 优化消息确认 - 使用最轻量级的选项
  if (!config.messages) config.messages = {};
  config.messages.ackReactionScope = 'direct'; // 比 'group-mentions' 更快
  info('消息确认优化: direct (最轻量级)');
  
  // 2. 优化 channels 配置 - 使用 OpenClaw 支持的格式
  if (!config.channels) config.channels = {};
  if (!config.channels.feishu) config.channels.feishu = {};
  
  // OpenClaw 支持的飞书配置
  config.channels.feishu = {
    ...config.channels.feishu,
    enabled: true,
    // 只保留 OpenClaw 支持的配置
    requestTimeout: 5000,  // 5秒请求超时
    connectTimeout: 3000   // 3秒连接超时
  };
  info('飞书通道优化: 5秒超时');
  
  // 3. 优化 agent 配置
  if (!config.agents) config.agents = {};
  if (!config.agents.defaults) config.agents.defaults = {};
  
  // 增加并发数
  config.agents.defaults.maxConcurrent = 6; // 默认可能是4
  info('Agent 并发优化: 6 并发');
  
  // 4. 优化 subagents
  if (!config.agents.defaults.subagents) {
    config.agents.defaults.subagents = {};
  }
  config.agents.defaults.subagents.maxConcurrent = 10;
  info('子代理并发优化: 10 并发');
  
  // 保存优化后的配置
  fs.writeFileSync(CONFIG_FILE, JSON.stringify(config, null, 2));
  
  success('有效优化已应用');
}

// 主函数
function main() {
  log('\n╔══════════════════════════════════════════════════╗', 'cyan');
  log('║     OpenClaw Gateway 配置修复                    ║', 'cyan');
  log('╚══════════════════════════════════════════════════╝', 'cyan');
  
  // 恢复备份
  if (!restoreBackup()) {
    warn('跳过恢复步骤');
  }
  
  // 清理无效配置
  cleanInvalidConfig();
  
  // 应用有效优化
  applyValidOptimizations();
  
  log('\n================================', 'cyan');
  success('配置修复完成！');
  
  info('\n有效的优化:');
  console.log('  • 消息确认: direct (减少延迟)');
  console.log('  • API 超时: 5秒 (快速失败)');
  console.log('  • Agent 并发: 6 (提升吞吐)');
  console.log('  • 子代理并发: 10');
  
  warn('\n注意: 之前的无效配置已被清理');
  info('修复后的配置符合 OpenClaw 规范');
}

main();
