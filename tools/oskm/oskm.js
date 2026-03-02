#!/usr/bin/env node
/**
 * OpenClaw Skill Manager (oskm)
 * 统一多 Agent Skills 管理工具
 * 
 * 架构设计：
 * 1. 统一存储：~/.openclaw/skills/ 作为唯一技能仓库
 * 2. 符号链接：各 Agent 技能目录软链到统一仓库
 * 3. 智能检测：自动识别系统中已安装的 AI Agent
 * 4. 多源安装：支持 Git/NPM/本地目录
 * 5. 开发模式：--link 参数实现即时同步
 */

const fs = require('fs');
const path = require('path');
const { execSync, spawn } = require('child_process');
const https = require('https');
const os = require('os');

// ==================== 配置 ====================
const CONFIG = {
  // 统一技能存储目录
  SKILLS_ROOT: path.join(os.homedir(), '.openclaw', 'skills'),
  // 配置目录
  CONFIG_DIR: path.join(os.homedir(), '.openclaw', 'config'),
  // 日志目录
  LOG_DIR: path.join(os.homedir(), '.openclaw', 'logs'),
  // 支持的 Agent 配置
  AGENTS: {
    'claude-code': {
      name: 'Claude Code',
      skillsDir: path.join(os.homedir(), '.claude', 'skills'),
      configFile: path.join(os.homedir(), '.claude', 'settings.json'),
      detectCmd: 'which claude'
    },
    'cursor': {
      name: 'Cursor',
      skillsDir: path.join(os.homedir(), '.cursor', 'skills'),
      configFile: path.join(os.homedir(), '.cursor', 'settings.json'),
      detectCmd: 'ls -la /Applications/Cursor.app 2>/dev/null || which cursor'
    },
    'opencode': {
      name: 'OpenCode',
      skillsDir: path.join(os.homedir(), '.opencode', 'skills'),
      configFile: path.join(os.homedir(), '.opencode', 'config.json'),
      detectCmd: 'which opencode'
    },
    'windsurf': {
      name: 'Windsurf',
      skillsDir: path.join(os.homedir(), '.windsurf', 'skills'),
      configFile: path.join(os.homedir(), '.windsurf', 'settings.json'),
      detectCmd: 'ls -la /Applications/Windsurf.app 2>/dev/null || which windsurf'
    },
    'cline': {
      name: 'Cline',
      skillsDir: path.join(os.homedir(), '.cline', 'skills'),
      detectCmd: 'ls -la ~/.vscode/extensions/saoudrizwan.claude-dev* 2>/dev/null'
    },
    'roo-code': {
      name: 'Roo Code',
      skillsDir: path.join(os.homedir(), '.roo', 'skills'),
      detectCmd: 'ls -la ~/.vscode/extensions/rooveterinaryinc.roo-cline* 2>/dev/null'
    },
    'github-copilot': {
      name: 'GitHub Copilot',
      skillsDir: path.join(os.homedir(), '.copilot', 'skills'),
      detectCmd: 'ls -la ~/.vscode/extensions/github.copilot* 2>/dev/null'
    },
    'continue': {
      name: 'Continue',
      skillsDir: path.join(os.homedir(), '.continue', 'skills'),
      configFile: path.join(os.homedir(), '.continue', 'config.json'),
      detectCmd: 'ls -la ~/.vscode/extensions/continue.continue* 2>/dev/null'
    },
    'codex': {
      name: 'Codex CLI',
      skillsDir: path.join(os.homedir(), '.codex', 'skills'),
      detectCmd: 'which codex'
    },
    'gemini-code': {
      name: 'Gemini Code',
      skillsDir: path.join(os.homedir(), '.gemini', 'skills'),
      detectCmd: 'which gemini'
    },
    'trae': {
      name: 'Trae',
      skillsDir: path.join(os.homedir(), '.trae', 'skills'),
      detectCmd: 'ls -la /Applications/Trae.app 2>/dev/null || which trae'
    },
    'openclaw': {
      name: 'OpenClaw',
      skillsDir: path.join(os.homedir(), '.openclaw', 'workspace', 'skills'),
      configFile: path.join(os.homedir(), '.openclaw', 'config.yaml'),
      detectCmd: 'which openclaw'
    }
  }
};

// ==================== 工具函数 ====================

const Colors = {
  reset: '\x1b[0m',
  bright: '\x1b[1m',
  dim: '\x1b[2m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
  magenta: '\x1b[35m',
  cyan: '\x1b[36m'
};

function log(msg, color = 'reset') {
  console.log(`${Colors[color]}${msg}${Colors.reset}`);
}

function error(msg) {
  console.error(`${Colors.red}✗ ${msg}${Colors.reset}`);
}

function success(msg) {
  console.log(`${Colors.green}✓ ${msg}${Colors.reset}`);
}

function info(msg) {
  console.log(`${Colors.blue}ℹ ${msg}${Colors.reset}`);
}

function warn(msg) {
  console.log(`${Colors.yellow}⚠ ${msg}${Colors.reset}`);
}

function ensureDir(dir) {
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true });
  }
}

function exec(cmd, options = {}) {
  try {
    return execSync(cmd, { encoding: 'utf8', stdio: 'pipe', ...options }).trim();
  } catch (e) {
    return null;
  }
}

function isInstalled(cmd) {
  return exec(cmd) !== null;
}

// ==================== 核心类 ====================

class SkillManager {
  constructor() {
    this.ensureDirs();
    this.installedAgents = this.detectAgents();
  }

  ensureDirs() {
    ensureDir(CONFIG.SKILLS_ROOT);
    ensureDir(CONFIG.CONFIG_DIR);
    ensureDir(CONFIG.LOG_DIR);
  }

  /**
   * 检测系统中已安装的 Agent
   */
  detectAgents() {
    const detected = {};
    log('\n🔍 检测系统中已安装的 AI Agent...', 'cyan');
    
    for (const [key, agent] of Object.entries(CONFIG.AGENTS)) {
      const isPresent = isInstalled(agent.detectCmd);
      detected[key] = {
        ...agent,
        installed: isPresent,
        linked: this.isAgentLinked(key)
      };
      
      const status = isPresent 
        ? `${Colors.green}✓${Colors.reset} 已安装` 
        : `${Colors.dim}○${Colors.reset} 未安装`;
      const linkStatus = detected[key].linked 
        ? `${Colors.green}[已链接]${Colors.reset}` 
        : '';
      
      console.log(`  ${status} ${agent.name} ${linkStatus}`);
    }
    
    const installedCount = Object.values(detected).filter(a => a.installed).length;
    log(`\n检测到 ${installedCount} 个已安装的 Agent\n`, 'cyan');
    
    return detected;
  }

  /**
   * 检查 Agent 是否已链接到统一技能目录
   */
  isAgentLinked(agentKey) {
    const agent = CONFIG.AGENTS[agentKey];
    if (!agent || !fs.existsSync(agent.skillsDir)) return false;
    
    try {
      const stats = fs.lstatSync(agent.skillsDir);
      if (!stats.isSymbolicLink()) return false;
      
      const linkTarget = fs.readlinkSync(agent.skillsDir);
      return linkTarget === CONFIG.SKILLS_ROOT;
    } catch (e) {
      return false;
    }
  }

  /**
   * 链接 Agent 到统一技能目录
   */
  linkAgent(agentKey) {
    const agent = this.installedAgents[agentKey];
    if (!agent) {
      error(`未知的 Agent: ${agentKey}`);
      return false;
    }

    if (!agent.installed) {
      warn(`${agent.name} 未安装，跳过链接`);
      return false;
    }

    if (agent.linked) {
      info(`${agent.name} 已经链接到统一技能目录`);
      return true;
    }

    try {
      // 备份原技能目录
      if (fs.existsSync(agent.skillsDir)) {
        const backupDir = `${agent.skillsDir}.backup.${Date.now()}`;
        fs.renameSync(agent.skillsDir, backupDir);
        info(`已备份原技能目录到: ${backupDir}`);
        
        // 迁移原有技能到统一目录
        if (fs.existsSync(backupDir)) {
          const skills = fs.readdirSync(backupDir).filter(f => {
            const stat = fs.statSync(path.join(backupDir, f));
            return stat.isDirectory() && !f.startsWith('.');
          });
          
          for (const skill of skills) {
            const src = path.join(backupDir, skill);
            const dest = path.join(CONFIG.SKILLS_ROOT, skill);
            if (!fs.existsSync(dest)) {
              fs.renameSync(src, dest);
              success(`迁移技能: ${skill}`);
            }
          }
        }
      }

      // 创建符号链接
      fs.symlinkSync(CONFIG.SKILLS_ROOT, agent.skillsDir, 'dir');
      success(`${agent.name} 已链接到统一技能目录`);
      
      agent.linked = true;
      return true;
    } catch (e) {
      error(`链接 ${agent.name} 失败: ${e.message}`);
      return false;
    }
  }

  /**
   * 取消 Agent 链接
   */
  unlinkAgent(agentKey) {
    const agent = this.installedAgents[agentKey];
    if (!agent) {
      error(`未知的 Agent: ${agentKey}`);
      return false;
    }

    if (!agent.linked) {
      info(`${agent.name} 未链接到统一技能目录`);
      return true;
    }

    try {
      fs.unlinkSync(agent.skillsDir);
      fs.mkdirSync(agent.skillsDir, { recursive: true });
      success(`${agent.name} 已取消链接，恢复独立技能目录`);
      
      agent.linked = false;
      return true;
    } catch (e) {
      error(`取消链接 ${agent.name} 失败: ${e.message}`);
      return false;
    }
  }

  /**
   * 安装技能
   */
  async install(skillSource, options = {}) {
    const { link = false, force = false } = options;
    
    log(`\n📦 安装技能: ${skillSource}`, 'cyan');
    
    // 解析技能来源
    const source = this.parseSource(skillSource);
    const skillName = source.name;
    const skillDir = path.join(CONFIG.SKILLS_ROOT, skillName);

    // 检查是否已存在
    if (fs.existsSync(skillDir) && !force) {
      warn(`技能 ${skillName} 已存在，使用 --force 覆盖`);
      return false;
    }

    try {
      ensureDir(skillDir);

      switch (source.type) {
        case 'git':
          await this.installFromGit(source, skillDir);
          break;
        case 'npm':
          await this.installFromNpm(source, skillDir);
          break;
        case 'local':
          await this.installFromLocal(source, skillDir, link);
          break;
        case 'github':
          await this.installFromGithub(source, skillDir);
          break;
        default:
          error(`不支持的安装源类型: ${source.type}`);
          return false;
      }

      // 验证技能结构
      if (this.validateSkill(skillDir)) {
        success(`技能 ${skillName} 安装成功`);
        
        // 显示已同步的 Agent
        const linkedAgents = Object.values(this.installedAgents)
          .filter(a => a.linked)
          .map(a => a.name);
        
        if (linkedAgents.length > 0) {
          info(`已同步到: ${linkedAgents.join(', ')}`);
        }
        
        return true;
      } else {
        warn(`技能 ${skillName} 安装完成，但结构可能不完整`);
        return true;
      }
    } catch (e) {
      error(`安装失败: ${e.message}`);
      // 清理
      if (fs.existsSync(skillDir)) {
        fs.rmSync(skillDir, { recursive: true });
      }
      return false;
    }
  }

  /**
   * 解析技能来源
   */
  parseSource(source) {
    // GitHub URL: https://github.com/user/repo/tree/branch/path
    if (source.match(/^https?:\/\/github\.com\//)) {
      const match = source.match(/github\.com\/([^\/]+)\/([^\/]+)(?:\/tree\/([^\/]+)(?:\/(.*))?)?/);
      if (match) {
        const [, owner, repo, branch = 'main', subPath] = match;
        const name = subPath ? path.basename(subPath) : repo;
        return {
          type: 'github',
          url: source,
          owner,
          repo,
          branch,
          subPath,
          name: name.replace(/^skill-/, '')
        };
      }
    }

    // Git URL
    if (source.match(/\.git$/)) {
      const name = path.basename(source, '.git');
      return { type: 'git', url: source, name: name.replace(/^skill-/, '') };
    }

    // NPM package
    if (source.match(/^(@[\w-]+\/)?skill-/) || source.match(/^(@[\w-]+\/)?[\w-]+-skill$/)) {
      return { type: 'npm', package: source, name: source.replace(/^@[\w-]+\//, '').replace(/^skill-/, '').replace(/-skill$/, '') };
    }

    // 本地目录
    if (fs.existsSync(source) && fs.statSync(source).isDirectory()) {
      const name = path.basename(source);
      return { type: 'local', path: source, name: name.replace(/^skill-/, '') };
    }

    // 默认当作 NPM 包名
    return { type: 'npm', package: source, name: source.replace(/^skill-/, '') };
  }

  /**
   * 从 Git 安装
   */
  async installFromGit(source, destDir) {
    const cmd = `git clone --depth 1 ${source.url} ${destDir}`;
    exec(cmd);
    
    // 如果是子目录，提取出来
    if (source.subPath) {
      const tempDir = `${destDir}.temp`;
      fs.renameSync(destDir, tempDir);
      fs.renameSync(path.join(tempDir, source.subPath), destDir);
      fs.rmSync(tempDir, { recursive: true });
    }
  }

  /**
   * 从 GitHub 安装
   */
  async installFromGithub(source, destDir) {
    // 使用 GitHub API 或直接 git clone
    const gitUrl = `https://github.com/${source.owner}/${source.repo}.git`;
    const cmd = source.subPath 
      ? `git clone --depth 1 --filter=blob:none --sparse -b ${source.branch} ${gitUrl} ${destDir} && cd ${destDir} && git sparse-checkout set ${source.subPath}`
      : `git clone --depth 1 -b ${source.branch} ${gitUrl} ${destDir}`;
    
    exec(cmd);
  }

  /**
   * 从 NPM 安装
   */
  async installFromNpm(source, destDir) {
    const tempDir = path.join(os.tmpdir(), `oskm-npm-${Date.now()}`);
    ensureDir(tempDir);
    
    exec(`cd ${tempDir} && npm pack ${source.package}`);
    
    const tarball = fs.readdirSync(tempDir).find(f => f.endsWith('.tgz'));
    if (!tarball) throw new Error('NPM 包下载失败');
    
    exec(`tar -xzf ${path.join(tempDir, tarball)} -C ${tempDir}`);
    
    const packageDir = path.join(tempDir, 'package');
    fs.cpSync(packageDir, destDir, { recursive: true });
    fs.rmSync(tempDir, { recursive: true });
  }

  /**
   * 从本地目录安装
   */
  async installFromLocal(source, destDir, link = false) {
    if (link) {
      // 创建符号链接（开发模式）
      fs.symlinkSync(source.path, destDir, 'dir');
      info(`开发模式: 已链接 ${source.path} → ${destDir}`);
    } else {
      // 复制
      fs.cpSync(source.path, destDir, { recursive: true });
    }
  }

  /**
   * 验证技能结构
   */
  validateSkill(skillDir) {
    const requiredFiles = ['SKILL.md'];
    const optionalFiles = ['package.json', 'README.md'];
    
    const files = fs.readdirSync(skillDir);
    
    for (const file of requiredFiles) {
      if (!files.includes(file)) {
        warn(`缺少必需文件: ${file}`);
        return false;
      }
    }
    
    return true;
  }

  /**
   * 卸载技能
   */
  uninstall(skillName) {
    log(`\n🗑️  卸载技能: ${skillName}`, 'cyan');
    
    const skillDir = path.join(CONFIG.SKILLS_ROOT, skillName);
    
    if (!fs.existsSync(skillDir)) {
      error(`技能 ${skillName} 不存在`);
      return false;
    }

    try {
      fs.rmSync(skillDir, { recursive: true });
      success(`技能 ${skillName} 已卸载`);
      
      // 显示已同步的 Agent
      const linkedAgents = Object.values(this.installedAgents)
        .filter(a => a.linked)
        .map(a => a.name);
      
      if (linkedAgents.length > 0) {
        info(`已从以下 Agent 同步卸载: ${linkedAgents.join(', ')}`);
      }
      
      return true;
    } catch (e) {
      error(`卸载失败: ${e.message}`);
      return false;
    }
  }

  /**
   * 列出已安装的技能
   */
  list() {
    log('\n📚 已安装的技能:', 'cyan');
    
    if (!fs.existsSync(CONFIG.SKILLS_ROOT)) {
      info('技能目录为空');
      return;
    }

    const skills = fs.readdirSync(CONFIG.SKILLS_ROOT).filter(f => {
      const stat = fs.statSync(path.join(CONFIG.SKILLS_ROOT, f));
      return stat.isDirectory() && !f.startsWith('.');
    });

    if (skills.length === 0) {
      info('暂无已安装的技能');
      info(`使用 "oskm install <skill>" 安装技能`);
      return;
    }

    // 获取技能详情
    const skillDetails = skills.map(name => {
      const skillDir = path.join(CONFIG.SKILLS_ROOT, name);
      const skillMdPath = path.join(skillDir, 'SKILL.md');
      let description = '暂无描述';
      
      if (fs.existsSync(skillMdPath)) {
        const content = fs.readFileSync(skillMdPath, 'utf8');
        const descMatch = content.match(/<description>(.*?)<\/description>/s) || 
                         content.match(/#\s+(.+)/);
        if (descMatch) description = descMatch[1].trim().slice(0, 50);
      }
      
      // 检查是否是符号链接（开发模式）
      const isLink = fs.lstatSync(skillDir).isSymbolicLink();
      
      return { name, description, isLink };
    });

    // 打印表格
    console.log(`\n  ${'名称'.padEnd(20)} ${'模式'.padEnd(8)} ${'描述'}`);
    console.log(`  ${'-'.repeat(80)}`);
    
    skillDetails.forEach(({ name, description, isLink }) => {
      const mode = isLink ? `${Colors.yellow}[link]${Colors.reset}` : 'copy';
      console.log(`  ${name.padEnd(20)} ${mode.padEnd(20)} ${description}`);
    });

    console.log(`\n  共 ${skills.length} 个技能`);
    
    // 显示 Agent 链接状态
    log('\n🔗 Agent 链接状态:', 'cyan');
    Object.entries(this.installedAgents).forEach(([key, agent]) => {
      const status = agent.linked 
        ? `${Colors.green}✓${Colors.reset} 已链接` 
        : `${Colors.dim}○${Colors.reset} 未链接`;
      console.log(`  ${status} ${agent.name}`);
    });
  }

  /**
   * 显示技能详情
   */
  show(skillName) {
    const skillDir = path.join(CONFIG.SKILLS_ROOT, skillName);
    const skillMdPath = path.join(skillDir, 'SKILL.md');
    
    if (!fs.existsSync(skillMdPath)) {
      error(`技能 ${skillName} 不存在或缺少 SKILL.md`);
      return;
    }

    log(`\n📖 技能详情: ${skillName}`, 'cyan');
    
    const content = fs.readFileSync(skillMdPath, 'utf8');
    
    // 解析 SKILL.md
    const name = content.match(/<name>(.*?)<\/name>/s)?.[1] || skillName;
    const description = content.match(/<description>(.*?)<\/description>/s)?.[1] || '暂无描述';
    const version = content.match(/<version>(.*?)<\/version>/s)?.[1] || 'unknown';
    const author = content.match(/<author>(.*?)<\/author>/s)?.[1] || 'unknown';
    
    console.log(`\n  名称: ${name}`);
    console.log(`  描述: ${description}`);
    console.log(`  版本: ${version}`);
    console.log(`  作者: ${author}`);
    console.log(`  路径: ${skillDir}`);
    
    // 显示文件列表
    const files = fs.readdirSync(skillDir);
    console.log(`\n  文件列表:`);
    files.forEach(f => {
      const stat = fs.statSync(path.join(skillDir, f));
      const size = stat.isFile() ? `(${Math.round(stat.size / 1024)}KB)` : '';
      console.log(`    ${f} ${Colors.dim}${size}${Colors.reset}`);
    });
  }

  /**
   * 链接所有已安装的 Agent
   */
  linkAll() {
    log('\n🔗 链接所有已安装的 Agent...', 'cyan');
    
    let linked = 0;
    for (const [key, agent] of Object.entries(this.installedAgents)) {
      if (agent.installed && !agent.linked) {
        if (this.linkAgent(key)) linked++;
      }
    }
    
    success(`成功链接 ${linked} 个 Agent`);
  }

  /**
   * 初始化配置
   */
  init() {
    log('\n🚀 初始化 OpenClaw Skill Manager...', 'cyan');
    
    // 创建目录结构
    ensureDir(CONFIG.SKILLS_ROOT);
    ensureDir(CONFIG.CONFIG_DIR);
    ensureDir(CONFIG.LOG_DIR);
    
    // 创建配置文件
    const configPath = path.join(CONFIG.CONFIG_DIR, 'oskm.json');
    if (!fs.existsSync(configPath)) {
      const defaultConfig = {
        version: '1.0.0',
        defaultAgent: 'openclaw',
        autoLink: true,
        mirrors: {
          npm: 'https://registry.npmmirror.com',
          github: 'https://ghproxy.com'
        }
      };
      fs.writeFileSync(configPath, JSON.stringify(defaultConfig, null, 2));
      success(`配置文件已创建: ${configPath}`);
    }
    
    // 链接所有已安装的 Agent
    if (this.installedAgents['openclaw']?.installed) {
      this.linkAgent('openclaw');
    }
    
    success('初始化完成！');
    info('使用 "oskm install <skill>" 安装你的第一个技能');
    info('使用 "oskm agents" 查看已检测到的 Agent');
  }

  /**
   * 更新技能
   */
  async update(skillName) {
    log(`\n🔄 更新技能: ${skillName}`, 'cyan');
    
    const skillDir = path.join(CONFIG.SKILLS_ROOT, skillName);
    
    if (!fs.existsSync(skillDir)) {
      error(`技能 ${skillName} 不存在`);
      return false;
    }

    // 检查是否是符号链接（开发模式不更新）
    if (fs.lstatSync(skillDir).isSymbolicLink()) {
      warn(`${skillName} 是开发模式链接，跳过更新`);
      return true;
    }

    // 尝试从 package.json 获取来源信息
    const packagePath = path.join(skillDir, 'package.json');
    if (fs.existsSync(packagePath)) {
      const pkg = JSON.parse(fs.readFileSync(packagePath, 'utf8'));
      
      if (pkg.repository?.url) {
        // 重新从 Git 安装
        await this.install(pkg.repository.url, { force: true });
        success(`${skillName} 已更新到最新版本`);
        return true;
      }
    }

    warn(`无法确定 ${skillName} 的更新来源`);
    return false;
  }

  /**
   * 搜索技能
   */
  async search(keyword) {
    log(`\n🔍 搜索技能: "${keyword}"`, 'cyan');
    
    // 本地搜索
    if (fs.existsSync(CONFIG.SKILLS_ROOT)) {
      const skills = fs.readdirSync(CONFIG.SKILLS_ROOT).filter(f => {
        const stat = fs.statSync(path.join(CONFIG.SKILLS_ROOT, f));
        return stat.isDirectory() && f.toLowerCase().includes(keyword.toLowerCase());
      });
      
      if (skills.length > 0) {
        info(`本地找到 ${skills.length} 个匹配技能:`);
        skills.forEach(s => console.log(`  • ${s}`));
      }
    }
    
    // TODO: 集成远程技能市场搜索
    info('远程技能市场搜索功能开发中...');
  }

  /**
   * 清理缓存
   */
  clean() {
    log('\n🧹 清理缓存...', 'cyan');
    
    const tempDir = path.join(os.tmpdir(), 'oskm-*');
    exec(`rm -rf ${tempDir}`);
    
    info('缓存已清理');
  }
}

// ==================== 命令行接口 ====================

function showHelp() {
  console.log(`
${Colors.cyan}OpenClaw Skill Manager (oskm)${Colors.reset}
统一多 Agent Skills 管理工具

${Colors.bright}用法:${Colors.reset}
  oskm <command> [options]

${Colors.bright}命令:${Colors.reset}
  init                    初始化配置
  agents                  检测并显示已安装的 Agent
  link <agent>            链接指定 Agent 到统一技能目录
  unlink <agent>          取消链接指定 Agent
  link-all                链接所有已安装的 Agent
  
  install <source>        安装技能
    --link, -l            开发模式（创建符号链接）
    --force, -f           强制覆盖已存在的技能
    
  uninstall <name>        卸载技能
  update <name>           更新技能到最新版本
  list, ls                列出已安装的技能
  show <name>             显示技能详情
  search <keyword>        搜索技能
  
  clean                   清理缓存
  version                 显示版本信息
  help                    显示帮助信息

${Colors.bright}安装源格式:${Colors.reset}
  GitHub:  oskm install https://github.com/user/repo/tree/main/skills/my-skill
  Git:     oskm install https://github.com/user/repo.git
  NPM:     oskm install @scope/skill-name
  本地:    oskm install ./my-skill --link

${Colors.bright}示例:${Colors.reset}
  oskm init
  oskm agents
  oskm link-all
  oskm install https://github.com/anthropics/skills/tree/main/skills/skill-creator
  oskm install ./my-skill --link
  oskm list
  oskm show skill-creator
`);
}

function showVersion() {
  console.log('oskm version 1.0.0');
}

async function main() {
  const args = process.argv.slice(2);
  const command = args[0];
  
  const manager = new SkillManager();

  switch (command) {
    case 'init':
      manager.init();
      break;
      
    case 'agents':
      // 已在构造函数中检测并显示
      break;
      
    case 'link':
      if (!args[1]) {
        error('请指定要链接的 Agent');
        info('可用选项: ' + Object.keys(CONFIG.AGENTS).join(', '));
        process.exit(1);
      }
      manager.linkAgent(args[1]);
      break;
      
    case 'unlink':
      if (!args[1]) {
        error('请指定要取消链接的 Agent');
        process.exit(1);
      }
      manager.unlinkAgent(args[1]);
      break;
      
    case 'link-all':
      manager.linkAll();
      break;
      
    case 'install':
      if (!args[1]) {
        error('请指定要安装的技能来源');
        process.exit(1);
      }
      
      const options = {
        link: args.includes('--link') || args.includes('-l'),
        force: args.includes('--force') || args.includes('-f')
      };
      
      await manager.install(args[1], options);
      break;
      
    case 'uninstall':
    case 'remove':
    case 'rm':
      if (!args[1]) {
        error('请指定要卸载的技能名称');
        process.exit(1);
      }
      manager.uninstall(args[1]);
      break;
      
    case 'update':
      if (!args[1]) {
        error('请指定要更新的技能名称');
        process.exit(1);
      }
      await manager.update(args[1]);
      break;
      
    case 'list':
    case 'ls':
      manager.list();
      break;
      
    case 'show':
    case 'info':
      if (!args[1]) {
        error('请指定要查看的技能名称');
        process.exit(1);
      }
      manager.show(args[1]);
      break;
      
    case 'search':
      if (!args[1]) {
        error('请指定搜索关键词');
        process.exit(1);
      }
      await manager.search(args[1]);
      break;
      
    case 'clean':
      manager.clean();
      break;
      
    case 'version':
    case '-v':
    case '--version':
      showVersion();
      break;
      
    case 'help':
    case '-h':
    case '--help':
    default:
      showHelp();
      break;
  }
}

main().catch(e => {
  error(e.message);
  process.exit(1);
});
