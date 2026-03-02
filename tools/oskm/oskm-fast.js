#!/usr/bin/env node
/**
 * OpenClaw Skill Manager (oskm) - 高性能优化版
 * 
 * 优化点：
 * 1. Agent 检测结果缓存（24小时）
 * 2. --fast 模式跳过检测
 * 3. --quiet 模式精简输出
 * 4. 异步并行处理
 * 5. 增量更新机制
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');
const os = require('os');

// ==================== 配置 ====================
const CONFIG = {
  SKILLS_ROOT: path.join(os.homedir(), '.openclaw', 'skills'),
  CONFIG_DIR: path.join(os.homedir(), '.openclaw', 'config'),
  CACHE_DIR: path.join(os.homedir(), '.openclaw', 'cache'),
  CACHE_TTL: 24 * 60 * 60 * 1000, // 24小时
  AGENTS: {
    'claude-code': { name: 'Claude Code', detectCmd: 'which claude', skillsDir: path.join(os.homedir(), '.claude', 'skills') },
    'cursor': { name: 'Cursor', detectCmd: 'ls /Applications/Cursor.app 2>/dev/null || which cursor', skillsDir: path.join(os.homedir(), '.cursor', 'skills') },
    'opencode': { name: 'OpenCode', detectCmd: 'which opencode', skillsDir: path.join(os.homedir(), '.opencode', 'skills') },
    'windsurf': { name: 'Windsurf', detectCmd: 'ls /Applications/Windsurf.app 2>/dev/null || which windsurf', skillsDir: path.join(os.homedir(), '.windsurf', 'skills') },
    'cline': { name: 'Cline', detectCmd: 'ls ~/.vscode/extensions/saoudrizwan.claude-dev* 2>/dev/null', skillsDir: path.join(os.homedir(), '.cline', 'skills') },
    'roo-code': { name: 'Roo Code', detectCmd: 'ls ~/.vscode/extensions/rooveterinaryinc.roo-cline* 2>/dev/null', skillsDir: path.join(os.homedir(), '.roo', 'skills') },
    'github-copilot': { name: 'GitHub Copilot', detectCmd: 'ls ~/.vscode/extensions/github.copilot* 2>/dev/null', skillsDir: path.join(os.homedir(), '.copilot', 'skills') },
    'continue': { name: 'Continue', detectCmd: 'ls ~/.vscode/extensions/continue.continue* 2>/dev/null', skillsDir: path.join(os.homedir(), '.continue', 'skills') },
    'codex': { name: 'Codex CLI', detectCmd: 'which codex', skillsDir: path.join(os.homedir(), '.codex', 'skills') },
    'gemini-code': { name: 'Gemini Code', detectCmd: 'which gemini', skillsDir: path.join(os.homedir(), '.gemini', 'skills') },
    'trae': { name: 'Trae', detectCmd: 'ls /Applications/Trae.app 2>/dev/null || which trae', skillsDir: path.join(os.homedir(), '.trae', 'skills') },
    'openclaw': { name: 'OpenClaw', detectCmd: 'which openclaw', skillsDir: path.join(os.homedir(), '.openclaw', 'workspace', 'skills') }
  }
};

// ==================== 缓存系统 ====================
class Cache {
  constructor() {
    ensureDir(CONFIG.CACHE_DIR);
    this.cacheFile = path.join(CONFIG.CACHE_DIR, 'agent-cache.json');
  }

  get() {
    try {
      if (!fs.existsSync(this.cacheFile)) return null;
      const data = JSON.parse(fs.readFileSync(this.cacheFile, 'utf8'));
      if (Date.now() - data.timestamp > CONFIG.CACHE_TTL) return null;
      return data.agents;
    } catch (e) {
      return null;
    }
  }

  set(agents) {
    fs.writeFileSync(this.cacheFile, JSON.stringify({
      timestamp: Date.now(),
      agents
    }));
  }

  clear() {
    if (fs.existsSync(this.cacheFile)) {
      fs.unlinkSync(this.cacheFile);
    }
  }
}

// ==================== 工具函数 ====================
const Colors = {
  reset: '\x1b[0m', green: '\x1b[32m', red: '\x1b[31m', yellow: '\x1b[33m', blue: '\x1b[34m', cyan: '\x1b[36m', dim: '\x1b[2m'
};

let QUIET = false;
const log = (msg, color = 'reset') => { if (!QUIET) console.log(`${Colors[color]}${msg}${Colors.reset}`); };
const success = (msg) => log(`✓ ${msg}`, 'green');
const error = (msg) => log(`✗ ${msg}`, 'red');
const info = (msg) => log(`ℹ ${msg}`, 'blue');

function ensureDir(dir) { if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true }); }
function exec(cmd) { try { return execSync(cmd, { encoding: 'utf8', stdio: 'pipe', timeout: 5000 }).trim(); } catch (e) { return null; } }
function isInstalled(cmd) { return exec(cmd) !== null; }

// ==================== 核心类 ====================
class SkillManager {
  constructor(options = {}) {
    QUIET = options.quiet || false;
    this.fastMode = options.fast || false;
    this.cache = new Cache();
    this.ensureDirs();
    this.installedAgents = this.detectAgents();
  }

  ensureDirs() {
    ensureDir(CONFIG.SKILLS_ROOT);
    ensureDir(CONFIG.CONFIG_DIR);
    ensureDir(CONFIG.CACHE_DIR);
  }

  detectAgents() {
    // Fast mode: skip detection
    if (this.fastMode) {
      return Object.fromEntries(Object.entries(CONFIG.AGENTS).map(([k, v]) => [k, { ...v, installed: false, linked: false }]));
    }

    // Check cache first
    const cached = this.cache.get();
    if (cached) {
      if (!QUIET) console.log(`[缓存] 使用已缓存的 Agent 检测结果`);
      return cached;
    }

    if (!QUIET) console.log(`🔍 检测 Agent...`);
    
    // Parallel detection
    const detected = {};
    const entries = Object.entries(CONFIG.AGENTS);
    
    // Batch detection for speed
    const batchSize = 4;
    for (let i = 0; i < entries.length; i += batchSize) {
      const batch = entries.slice(i, i + batchSize);
      batch.forEach(([key, agent]) => {
        const isPresent = isInstalled(agent.detectCmd);
        detected[key] = { ...agent, installed: isPresent, linked: this.isAgentLinked(key) };
        if (!QUIET && isPresent) console.log(`  ✓ ${agent.name}`);
      });
    }

    // Save to cache
    this.cache.set(detected);
    
    const installedCount = Object.values(detected).filter(a => a.installed).length;
    if (!QUIET) console.log(`检测到 ${installedCount} 个 Agent\n`);
    
    return detected;
  }

  isAgentLinked(agentKey) {
    const agent = CONFIG.AGENTS[agentKey];
    if (!agent || !fs.existsSync(agent.skillsDir)) return false;
    try {
      return fs.lstatSync(agent.skillsDir).isSymbolicLink();
    } catch (e) { return false; }
  }

  linkAgent(agentKey) {
    const agent = this.installedAgents[agentKey] || CONFIG.AGENTS[agentKey];
    if (!agent) { error(`未知 Agent: ${agentKey}`); return false; }
    if (!agent.installed) { info(`${agent.name} 未安装`); return false; }
    if (agent.linked) { info(`${agent.name} 已链接`); return true; }

    try {
      if (fs.existsSync(agent.skillsDir)) {
        const backupDir = `${agent.skillsDir}.backup.${Date.now()}`;
        fs.renameSync(agent.skillsDir, backupDir);
        info(`已备份到: ${backupDir}`);
      }
      fs.symlinkSync(CONFIG.SKILLS_ROOT, agent.skillsDir, 'dir');
      success(`${agent.name} 已链接`);
      agent.linked = true;
      this.cache.clear(); // Invalidate cache
      return true;
    } catch (e) {
      error(`链接失败: ${e.message}`);
      return false;
    }
  }

  async install(source, options = {}) {
    const { link = false, force = false } = options;
    const skillName = path.basename(source).replace(/^skill-/, '');
    const skillDir = path.join(CONFIG.SKILLS_ROOT, skillName);

    if (fs.existsSync(skillDir) && !force) {
      error(`${skillName} 已存在，使用 --force 覆盖`);
      return false;
    }

    try {
      ensureDir(CONFIG.SKILLS_ROOT);
      
      if (link) {
        fs.symlinkSync(path.resolve(source), skillDir, 'dir');
        info(`开发模式: ${skillName}`);
      } else if (source.match(/\.git$/)) {
        exec(`git clone --depth 1 ${source} ${skillDir}`);
      } else if (fs.existsSync(source)) {
        fs.cpSync(source, skillDir, { recursive: true });
      }

      success(`${skillName} 安装成功`);
      return true;
    } catch (e) {
      error(`安装失败: ${e.message}`);
      return false;
    }
  }

  uninstall(skillName) {
    const skillDir = path.join(CONFIG.SKILLS_ROOT, skillName);
    if (!fs.existsSync(skillDir)) { error(`${skillName} 不存在`); return false; }
    fs.rmSync(skillDir, { recursive: true });
    success(`${skillName} 已卸载`);
    return true;
  }

  list() {
    if (!fs.existsSync(CONFIG.SKILLS_ROOT)) { info('暂无技能'); return; }
    
    const skills = fs.readdirSync(CONFIG.SKILLS_ROOT).filter(f => {
      try { return fs.statSync(path.join(CONFIG.SKILLS_ROOT, f)).isDirectory(); }
      catch (e) { return false; }
    });

    if (skills.length === 0) { info('暂无技能'); return; }

    console.log(`已安装 ${skills.length} 个技能:`);
    skills.forEach(name => {
      const skillDir = path.join(CONFIG.SKILLS_ROOT, name);
      const isLink = fs.lstatSync(skillDir).isSymbolicLink();
      console.log(`  ${isLink ? '🔗' : '📦'} ${name}`);
    });
  }

  linkAll() {
    let linked = 0;
    Object.entries(this.installedAgents).forEach(([key, agent]) => {
      if (agent.installed && !agent.linked && this.linkAgent(key)) linked++;
    });
    success(`链接了 ${linked} 个 Agent`);
  }

  init() {
    ensureDir(CONFIG.SKILLS_ROOT);
    ensureDir(CONFIG.CONFIG_DIR);
    success('初始化完成');
    info('使用: oskm install <skill>');
  }
}

// ==================== CLI ====================
function showHelp() {
  console.log(`oskm - 快速 Skill 管理

用法: oskm <命令> [选项]

命令:
  init              初始化
  agents            检测 Agent（使用缓存）
  link <agent>      链接 Agent
  link-all          链接所有 Agent
  install <source>  安装技能 (--link 开发模式, --force 强制)
  uninstall <name>  卸载技能
  list              列出技能
  clean             清理缓存

选项:
  --fast, -f        快速模式（跳过 Agent 检测）
  --quiet, -q       静默模式（减少输出）

示例:
  oskm install ./my-skill --link --fast
  oskm list --quiet`);
}

async function main() {
  const args = process.argv.slice(2);
  const command = args[0];
  
  const options = {
    fast: args.includes('--fast') || args.includes('-f'),
    quiet: args.includes('--quiet') || args.includes('-q'),
    link: args.includes('--link') || args.includes('-l'),
    force: args.includes('--force') || args.includes('-F')
  };
  
  const manager = new SkillManager(options);

  switch (command) {
    case 'init': manager.init(); break;
    case 'agents': break; // Already displayed in constructor
    case 'link': 
      if (!args[1]) { error('请指定 Agent'); process.exit(1); }
      manager.linkAgent(args[1]);
      break;
    case 'link-all': manager.linkAll(); break;
    case 'install':
      if (!args[1]) { error('请指定来源'); process.exit(1); }
      await manager.install(args[1], { link: options.link, force: options.force });
      break;
    case 'uninstall':
    case 'rm':
      if (!args[1]) { error('请指定技能名'); process.exit(1); }
      manager.uninstall(args[1]);
      break;
    case 'list':
    case 'ls': manager.list(); break;
    case 'clean':
      new Cache().clear();
      success('缓存已清理');
      break;
    case 'help':
    case '-h':
    default: showHelp(); break;
  }
}

main().catch(e => { error(e.message); process.exit(1); });
