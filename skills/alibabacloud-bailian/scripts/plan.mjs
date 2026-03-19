#!/usr/bin/env node
/**
 * 阿里云百炼 Plan 管理脚本
 * 支持切换不同的AI使用方案
 */

import { readFileSync, writeFileSync } from 'fs';
import { dirname, join } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const BASE_DIR = join(__dirname, '..');

const PLANS_FILE = join(BASE_DIR, 'plans.json');

function loadPlans() {
  try {
    return JSON.parse(readFileSync(PLANS_FILE, 'utf-8'));
  } catch (e) {
    console.error('❌ 无法加载plans.json');
    process.exit(1);
  }
}

function savePlans(plans) {
  writeFileSync(PLANS_FILE, JSON.stringify(plans, null, 2));
}

function listPlans() {
  const plans = loadPlans();
  console.log('\n📋 可用方案列表:\n');
  
  Object.entries(plans.plans).forEach(([key, plan]) => {
    const isDefault = plans.default_plan === key ? ' ✓ 当前默认' : '';
    console.log(`  ${key.padEnd(12)} - ${plan.name} (${plan.model})${isDefault}`);
    console.log(`             ${plan.description}`);
    console.log();
  });
}

function switchPlan(planName) {
  const plans = loadPlans();
  
  if (!plans.plans[planName]) {
    console.error(`❌ 未知方案: ${planName}`);
    console.log('\n可用方案:');
    Object.keys(plans.plans).forEach(key => console.log(`  - ${key}`));
    process.exit(1);
  }
  
  plans.default_plan = planName;
  savePlans(plans);
  
  const plan = plans.plans[planName];
  console.log(`\n✅ 已切换到: ${plan.name}`);
  console.log(`   模型: ${plan.model}`);
  console.log(`   描述: ${plan.description}`);
  console.log(`   温度: ${plan.temperature}`);
  console.log(`   最大Token: ${plan.max_tokens}`);
}

function showCurrentPlan() {
  const plans = loadPlans();
  const current = plans.plans[plans.default_plan];
  
  console.log('\n🎯 当前方案:\n');
  console.log(`  名称: ${current.name}`);
  console.log(`  模型: ${current.model}`);
  console.log(`  描述: ${current.description}`);
  console.log(`  温度: ${current.temperature}`);
  console.log(`  最大Token: ${current.max_tokens}`);
}

function showHelp() {
  console.log(`
🎛️ 阿里云百炼 Plan 管理器

用法: node plan.mjs <命令> [参数]

命令:
  list              列出所有可用方案
  switch <plan>    切换到指定方案 (coding/general/creative/analysis)
  current           显示当前方案
  
示例:
  node plan.mjs list
  node plan.mjs switch coding
  node plan.mjs current

方案说明:
  coding    - 代码生成专用 (qwen-coder-plus)
  general   - 通用对话 (qwen-plus)
  creative  - 创意写作 (qwen-max)
  analysis  - 数据分析 (qwen-max)
`);
}

// 主程序
const args = process.argv.slice(2);

if (args.length === 0) {
  showHelp();
  process.exit(0);
}

const command = args[0];

switch (command) {
  case 'list':
  case 'ls':
    listPlans();
    break;
  case 'switch':
  case 'use':
    if (!args[1]) {
      console.error('❌ 请指定方案名称');
      process.exit(1);
    }
    switchPlan(args[1]);
    break;
  case 'current':
    showCurrentPlan();
    break;
  case 'help':
  case '-h':
  case '--help':
    showHelp();
    break;
  default:
    console.error(`❌ 未知命令: ${command}`);
    showHelp();
    process.exit(1);
}
