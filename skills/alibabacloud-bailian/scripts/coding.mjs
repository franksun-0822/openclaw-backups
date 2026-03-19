#!/usr/bin/env node
/**
 * 阿里云百炼 Coding 专用脚本
 * 针对编程任务优化，使用 qwen-coder-plus 模型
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

// Coding专用系统提示词
const CODING_SYSTEM_PROMPT = `你是一位专业的编程专家，擅长：
- 编写清晰、高效、可维护的代码
- 代码审查和优化建议
- 解释复杂的技术概念
- 提供最佳实践和设计模式建议

输出规范：
1. 代码必须包含必要的注释
2. 提供使用示例
3. 说明关键思路和注意事项
4. 如有多种方案，给出推荐方案及理由`;

function showHelp() {
  console.log(`
🚀 阿里云百炼 Coding Plan - 代码生成专用

用法: node coding.mjs <prompt> [选项]

选项:
  --lang <lang>     指定编程语言 (如: python, javascript, java, go)
  --review          代码审查模式 (输入代码文件路径)
  --explain         解释代码模式
  --optimize        优化代码模式
  -h, --help        显示帮助

示例:
  # 生成代码
  node coding.mjs "写一个Python爬虫抓取网页标题" --lang python
  
  # 代码审查
  node coding.mjs "./src/app.js" --review
  
  # 解释代码
  node coding.mjs "解释什么是Python装饰器" --explain
  
  # 优化代码
  node coding.mjs "优化这段代码的性能" --optimize

当前模型: qwen-coder-plus (代码专用模型)
`);
}

async function generateCode(prompt, language) {
  if (!API_KEY) {
    console.error('❌ 错误: 未找到API Key');
    process.exit(1);
  }

  const langHint = language ? `请使用${language}语言编写代码。` : '';
  
  const body = {
    model: 'qwen-coder-plus',
    messages: [
      { role: 'system', content: CODING_SYSTEM_PROMPT },
      { role: 'user', content: `${langHint}\n\n${prompt}` }
    ],
    max_tokens: 4000,
    temperature: 0.3  // 代码生成用较低temperature更稳定
  };

  try {
    console.log('🤖 正在生成代码...\n');
    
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
    console.error('❌ 错误:', error.message);
    process.exit(1);
  }
}

async function reviewCode(filePath) {
  try {
    const code = readFileSync(filePath, 'utf-8');
    const prompt = `请审查以下代码，提供：
1. 代码质量评估
2. 潜在问题和bug
3. 改进建议
4. 最佳实践建议

代码内容：
\`\`\`
${code}
\`\`\``;

    await generateCode(prompt, null);
  } catch (e) {
    console.error(`❌ 无法读取文件: ${filePath}`);
    process.exit(1);
  }
}

// 解析命令行参数
const args = process.argv.slice(2);

if (args.length === 0 || args.includes('-h') || args.includes('--help')) {
  showHelp();
  process.exit(0);
}

const input = args[0];
let language = null;
let mode = 'generate';

for (let i = 1; i < args.length; i++) {
  if (args[i] === '--lang' && args[i + 1]) {
    language = args[i + 1];
    i++;
  } else if (args[i] === '--review') {
    mode = 'review';
  } else if (args[i] === '--explain') {
    mode = 'explain';
  } else if (args[i] === '--optimize') {
    mode = 'optimize';
  }
}

if (mode === 'review') {
  reviewCode(input);
} else if (mode === 'explain') {
  generateCode(`请详细解释：${input}`, null);
} else if (mode === 'optimize') {
  generateCode(`请优化以下代码，并解释优化思路：${input}`, language);
} else {
  generateCode(input, language);
}
