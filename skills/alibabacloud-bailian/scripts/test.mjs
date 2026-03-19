#!/usr/bin/env node
/**
 * 测试阿里云百炼API连接 (DashScope API)
 */

import { readFileSync } from 'fs';
import { dirname, join } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const BASE_DIR = join(__dirname, '..');

function loadConfig() {
  try {
    const metaPath = join(BASE_DIR, '_meta.json');
    const meta = JSON.parse(readFileSync(metaPath, 'utf-8'));
    return meta.env?.ALIBABACLOUD_BAILIAN_API_KEY || process.env.ALIBABACLOUD_BAILIAN_API_KEY;
  } catch (e) {
    return process.env.ALIBABACLOUD_BAILIAN_API_KEY;
  }
}

const API_KEY = loadConfig();

// DashScope API endpoint
const API_URL = 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions';

async function testConnection() {
  console.log('🔄 正在测试阿里云百炼API连接...\n');

  if (!API_KEY) {
    console.error('❌ 错误: 未找到API Key');
    console.log('请确保在 _meta.json 中配置了 ALIBABACLOUD_BAILIAN_API_KEY');
    process.exit(1);
  }

  console.log('✓ API Key 已配置');
  console.log(`✓ Key前缀: ${API_KEY.substring(0, 10)}...`);
  console.log(`✓ API端点: ${API_URL}`);

  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${API_KEY}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        model: 'qwen-turbo',
        messages: [
          { role: 'user', content: '你好，请回复"API测试成功"' }
        ],
        max_tokens: 50
      })
    });

    if (!response.ok) {
      const error = await response.text();
      throw new Error(`API请求失败 (${response.status}): ${error}`);
    }

    const data = await response.json();
    
    if (data.choices?.[0]?.message?.content) {
      console.log('\n✅ API连接测试成功!');
      console.log('\n模型回复:');
      console.log(data.choices[0].message.content);
      console.log('\n📋 可用模型:');
      console.log('  • qwen-max - 通义千问Max (最强能力)');
      console.log('  • qwen-plus - 通义千问Plus (均衡选择)');
      console.log('  • qwen-turbo - 通义千问Turbo (快速响应)');
      console.log('  • qwen-coder-plus - 代码专用模型');
      console.log('  • qwen-vl-plus - 视觉理解模型');
      console.log('\n💡 使用方法:');
      console.log('  node chat.mjs "你的问题" --model qwen-max');
    } else {
      console.log('\n⚠️ 收到响应但格式异常:');
      console.log(JSON.stringify(data, null, 2));
    }
  } catch (error) {
    console.error('\n❌ 连接失败:', error.message);
    console.log('\n💡 故障排查:');
    console.log('  1. 确认API Key是否正确 (从阿里云控制台复制)');
    console.log('  2. 确认账号已开通百炼服务');
    console.log('  3. 检查账号是否有足够的额度');
    process.exit(1);
  }
}

testConnection();
