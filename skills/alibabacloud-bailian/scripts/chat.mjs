#!/usr/bin/env node
/**
 * 阿里云百炼API调用脚本 (DashScope OpenAI兼容模式)
 * 支持通义千问系列模型
 */

import { readFileSync } from 'fs';
import { dirname, join } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const BASE_DIR = join(__dirname, '..');

// 读取配置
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
const API_URL = 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions';

function showHelp() {
  console.log(`
用法: node chat.mjs <prompt> [选项]

选项:
  --model <model>    选择模型 (默认: qwen-max)
                     可选: qwen-max, qwen-plus, qwen-turbo, qwen-coder-plus, qwen-vl-plus
  --system <text>    设置系统提示词
  -h, --help         显示帮助

示例:
  node chat.mjs "你好"
  node chat.mjs "写一段Python代码" --model qwen-coder-plus
  node chat.mjs "解释量子计算" --model qwen-plus

支持的模型:
  qwen-max       - 通义千问Max (最强能力, 适合复杂任务)
  qwen-plus      - 通义千问Plus (均衡选择, 性价比最佳)
  qwen-turbo     - 通义千问Turbo (快速响应, 适合简单任务)
  qwen-coder-plus - 代码专用 (编程任务)
  qwen-vl-plus   - 视觉理解 (图片分析)
`);
}

async function chat(prompt, options = {}) {
  if (!API_KEY) {
    console.error('错误: 未找到API Key，请设置 ALIBABACLOUD_BAILIAN_API_KEY 环境变量');
    process.exit(1);
  }

  const model = options.model || 'qwen-max';

  const body = {
    model: model,
    messages: [
      ...(options.system ? [{ role: 'system', content: options.system }] : []),
      { role: 'user', content: prompt }
    ],
    max_tokens: 2000,
    temperature: 0.7
  };

  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${API_KEY}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(body)
    });

    if (!response.ok) {
      const error = await response.text();
      throw new Error(`API请求失败 (${response.status}): ${error}`);
    }

    const data = await response.json();
    
    if (data.choices?.[0]?.message?.content) {
      console.log(data.choices[0].message.content);
    } else {
      console.log('API响应:', JSON.stringify(data, null, 2));
    }
  } catch (error) {
    console.error('错误:', error.message);
    process.exit(1);
  }
}

// 解析命令行参数
const args = process.argv.slice(2);

if (args.length === 0 || args.includes('-h') || args.includes('--help')) {
  showHelp();
  process.exit(0);
}

const prompt = args[0];
const options = {
  model: 'qwen-max'
};

for (let i = 1; i < args.length; i++) {
  if (args[i] === '--model' && args[i + 1]) {
    options.model = args[i + 1];
    i++;
  } else if (args[i] === '--system' && args[i + 1]) {
    options.system = args[i + 1];
    i++;
  }
}

chat(prompt, options);
