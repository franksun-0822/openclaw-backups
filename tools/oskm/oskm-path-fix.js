#!/usr/bin/env node
/**
 * Gateway 路径修复工具
 * 修复 /Users/sunhongliaw/ 错误路径问题
 */

const fs = require('fs');
const path = require('path');
const os = require('os');
const { execSync } = require('child_process');

const C = {
  reset: '\x1b[0m', green: '\x1b[32m', red: '\x1b[31m', yellow: '\x1b[33m',
  blue: '\x1b[34m', cyan: '\x1b[36m', dim: '\x1b[2m'
};

const log = (msg, color = 'reset') => console.log(`${C[color]}${msg}${C.reset}`);
const success = (msg) => log(`✓ ${msg}`, 'green');
const error = (msg) => log(`✗ ${msg}`, 'red');
const warn = (msg) => log(`⚠ ${msg}`, 'yellow');
const info = (msg) => log(`ℹ ${msg}`, 'blue');

// ==================== 路径修复器 ====================
class PathFixer {
  constructor() {
    this.homeDir = os.homedir();
    this.wrongPath = '/Users/sunhongliaw';
    this.correctPath = '/Users/sunhongliang';
  }

  /**
   * 检查路径问题
   */
  diagnose() {
    log('\n🔍 诊断路径配置...', 'cyan');

    const issues = [];

    // 检查 HOME 环境变量
    if (process.env.HOME !== this.correctPath) {
      issues.push(`HOME 环境变量异常: ${process.env.HOME}`);
    }

    // 检查是否存在错误路径的符号链接或文件
    if (fs.existsSync(this.wrongPath)) {
      issues.push(`发现错误路径存在: ${this.wrongPath}`);
    }

    // 检查 OpenClaw 配置
    const openclawDir = path.join(this.homeDir, '.openclaw');
    if (!fs.existsSync(openclawDir)) {
      issues.push(`OpenClaw 目录不存在: ${openclawDir}`);
    }

    // 检查 Gateway 配置
    const gatewayConfig = path.join(openclawDir, 'config', 'gateway.yaml');
    if (!fs.existsSync(gatewayConfig)) {
      issues.push(`Gateway 配置不存在: ${gatewayConfig}`);
    }

    if (issues.length === 0) {
      success('路径配置检查通过');
    } else {
      warn(`发现 ${issues.length} 个问题:`);
      issues.forEach((issue, i) => console.log(`  ${i + 1}. ${issue}`));
    }

    return issues;
  }

  /**
   * 修复 Gateway 配置路径
   */
  fixGatewayConfig() {
    log('\n🔧 修复 Gateway 配置...', 'cyan');

    const configDir = path.join(this.homeDir, '.openclaw', 'config');
    const gatewayYaml = path.join(configDir, 'gateway.yaml');

    // 确保配置目录存在
    if (!fs.existsSync(configDir)) {
      fs.mkdirSync(configDir, { recursive: true });
      info(`创建配置目录: ${configDir}`);
    }

    // 检查现有配置
    if (fs.existsSync(gatewayYaml)) {
      const content = fs.readFileSync(gatewayYaml, 'utf8');
      
      // 检查是否包含错误路径
      if (content.includes(this.wrongPath)) {
        warn('发现配置中包含错误路径，正在修复...');
        const fixed = content.replace(new RegExp(this.wrongPath, 'g'), this.correctPath);
        fs.writeFileSync(gatewayYaml, fixed);
        success('Gateway 配置已修复');
      } else {
        info('Gateway 配置路径正确');
      }
    } else {
      warn('Gateway 配置不存在，创建默认配置...');
      this.createDefaultGatewayConfig(gatewayYaml);
    }

    // 验证写入权限
    try {
      const testFile = path.join(configDir, '.write-test');
      fs.writeFileSync(testFile, 'test');
      fs.unlinkSync(testFile);
      success('配置目录写入权限正常');
    } catch (e) {
      error(`配置目录写入失败: ${e.message}`);
    }
  }

  /**
   * 创建默认 Gateway 配置
   */
  createDefaultGatewayConfig(configPath) {
    const defaultConfig = `# OpenClaw Gateway 配置
# 自动生成时间: ${new Date().toISOString()}

gateway:
  port: 18789
  mode: local
  
  # 消息队列优化
  messageQueue:
    maxSize: 500
    flushInterval: 20ms
    batchSize: 5
    compression: true
  
  # 飞书通道配置
  channels:
    feishu:
      timeout: 5000ms
      retry:
        maxRetries: 2
        initialDelay: 100ms
      pollInterval: 1000ms
  
  # HTTP 客户端
  http:
    timeout: 10000ms
    keepAlive: true
    maxSockets: 20
  
  # 日志配置
  logging:
    level: warn
    console: false
  
  # 性能优化
  performance:
    enableCompression: true
    enableCaching: true
    cacheTtl: 300000
`;

    fs.writeFileSync(configPath, defaultConfig);
    success(`默认配置已创建: ${configPath}`);
  }

  /**
   * 修复环境变量
   */
  fixEnvironment() {
    log('\n🌐 检查环境变量...', 'cyan');

    const shellRcFiles = ['.zshrc', '.bashrc', '.bash_profile'];
    let found = false;

    for (const rcFile of shellRcFiles) {
      const rcPath = path.join(this.homeDir, rcFile);
      if (fs.existsSync(rcPath)) {
        const content = fs.readFileSync(rcPath, 'utf8');
        
        // 检查是否包含错误路径
        if (content.includes(this.wrongPath)) {
          warn(`${rcFile} 中包含错误路径，正在修复...`);
          const fixed = content.replace(new RegExp(this.wrongPath, 'g'), this.correctPath);
          fs.writeFileSync(rcPath, fixed);
          success(`${rcFile} 已修复`);
          found = true;
        }
      }
    }

    if (!found) {
      info('环境变量配置正常');
    }
  }

  /**
   * 清理可能的错误路径符号链接
   */
  cleanupWrongPaths() {
    log('\n🧹 清理错误路径...', 'cyan');

    const possibleWrongPaths = [
      this.wrongPath,
      path.join(this.homeDir, '..', 'sunhongliaw'),
    ];

    for (const wrongPath of possibleWrongPaths) {
      if (fs.existsSync(wrongPath)) {
        warn(`发现错误路径: ${wrongPath}`);
        try {
          const stat = fs.lstatSync(wrongPath);
          if (stat.isSymbolicLink()) {
            fs.unlinkSync(wrongPath);
            success(`已删除错误符号链接: ${wrongPath}`);
          } else if (stat.isDirectory()) {
            warn(`错误路径是目录: ${wrongPath}，请手动检查`);
          }
        } catch (e) {
          error(`清理失败: ${e.message}`);
        }
      }
    }

    info('错误路径清理完成');
  }

  /**
   * 重启 Gateway 服务
   */
  restartGateway() {
    log('\n🔄 重启 Gateway 服务...', 'cyan');

    try {
      // 停止现有 Gateway 进程
      execSync('pkill -f "openclaw-gateway" 2>/dev/null || true', { stdio: 'ignore' });
      info('已停止现有 Gateway 进程');

      // 等待进程完全停止
      setTimeout(() => {
        try {
          // 启动 Gateway
          execSync('openclaw gateway start', { stdio: 'inherit' });
          success('Gateway 已重启');
        } catch (e) {
          error(`Gateway 启动失败: ${e.message}`);
        }
      }, 2000);
    } catch (e) {
      warn(`重启过程出现问题: ${e.message}`);
    }
  }

  /**
   * 验证修复结果
   */
  verify() {
    log('\n✅ 验证修复结果...', 'cyan');

    const checks = [
      { name: 'HOME 环境变量', test: () => process.env.HOME === this.correctPath },
      { name: 'OpenClaw 目录', test: () => fs.existsSync(path.join(this.homeDir, '.openclaw')) },
      { name: 'Gateway 配置', test: () => fs.existsSync(path.join(this.homeDir, '.openclaw', 'config', 'gateway.yaml')) },
      { name: '配置写入权限', test: () => {
        try {
          const testFile = path.join(this.homeDir, '.openclaw', 'config', '.verify-test');
          fs.writeFileSync(testFile, 'test');
          fs.unlinkSync(testFile);
          return true;
        } catch (e) {
          return false;
        }
      }}
    ];

    let passed = 0;
    checks.forEach(check => {
      const result = check.test();
      if (result) {
        success(check.name);
        passed++;
      } else {
        error(check.name);
      }
    });

    log(`\n检查结果: ${passed}/${checks.length} 项通过`, passed === checks.length ? 'green' : 'yellow');
    return passed === checks.length;
  }

  /**
   * 创建预防脚本
   */
  createPreventionScript() {
    log('\n🛡️ 创建预防措施...', 'cyan');

    const scriptDir = path.join(this.homeDir, '.openclaw', 'tools', 'oskm');
    const scriptPath = path.join(scriptDir, 'path-guard.sh');

    const script = `#!/bin/bash
# OpenClaw 路径守护脚本
# 自动检测和修复路径问题

HOME_DIR="$HOME"
WRONG_PATH="/Users/sunhongliaw"
CORRECT_PATH="/Users/sunhongliang"

# 检查路径
check_path() {
    # 检查 HOME 环境变量
    if [[ "$HOME" != "$CORRECT_PATH" ]]; then
        echo "⚠️  HOME 环境变量异常: $HOME"
        return 1
    fi

    # 检查 Gateway 配置
    if [[ -f "$HOME/.openclaw/config/gateway.yaml" ]]; then
        if grep -q "$WRONG_PATH" "$HOME/.openclaw/config/gateway.yaml" 2>/dev/null; then
            echo "⚠️  Gateway 配置包含错误路径"
            return 1
        fi
    fi

    return 0
}

# 自动修复
fix_path() {
    echo "🔧 自动修复路径问题..."
    
    # 修复 Gateway 配置
    if [[ -f "$HOME/.openclaw/config/gateway.yaml" ]]; then
        sed -i.bak "s|$WRONG_PATH|$CORRECT_PATH|g" "$HOME/.openclaw/config/gateway.yaml"
        echo "✅ Gateway 配置已修复"
    fi
}

# 主逻辑
if ! check_path; then
    fix_path
    echo "🔄 请重启 OpenClaw Gateway 使修复生效"
else
    echo "✅ 路径配置正常"
fi
`;

    fs.mkdirSync(scriptDir, { recursive: true });
    fs.writeFileSync(scriptPath, script);
    fs.chmodSync(scriptPath, 0o755);

    success(`路径守护脚本已创建: ${scriptPath}`);

    // 添加到 crontab（如果可用）
    try {
      execSync('which crontab', { stdio: 'ignore' });
      info('建议手动添加定时检查: crontab -e');
      info('添加: */30 * * * * ' + scriptPath);
    } catch (e) {
      // crontab 不可用，忽略
    }
  }

  /**
   * 执行全部修复
   */
  fixAll() {
    log('\n═══════════════════════════════════════', 'cyan');
    log('   Gateway 路径修复工具', 'cyan');
    log('═══════════════════════════════════════\n', 'cyan');

    this.diagnose();
    this.cleanupWrongPaths();
    this.fixGatewayConfig();
    this.fixEnvironment();
    
    const verifySuccess = this.verify();
    this.createPreventionScript();

    log('\n═══════════════════════════════════════', 'cyan');
    if (verifySuccess) {
      log('✓ 路径修复完成！', 'green');
      info('\n建议操作:');
      info('1. 重启 OpenClaw Gateway: openclaw gateway restart');
      info('2. 验证修复结果: openclaw status');
    } else {
      warn('路径修复部分完成，请检查上述错误');
    }
    log('═══════════════════════════════════════\n', 'cyan');

    return success;
  }
}

// ==================== CLI ====================
function showHelp() {
  console.log(`oskm-path-fix - Gateway 路径修复工具

用法: oskm-path-fix <命令>

命令:
  fix, f        执行全部修复（默认）
  diagnose, d   仅诊断问题
  verify, v     验证当前配置
  guard, g      创建预防脚本

示例:
  oskm-path-fix fix        # 执行完整修复
  oskm-path-fix diagnose   # 仅诊断问题`);
}

function main() {
  const args = process.argv.slice(2);
  const cmd = args[0] || 'fix';

  const fixer = new PathFixer();

  switch (cmd) {
    case 'fix':
    case 'f':
      fixer.fixAll();
      break;
    case 'diagnose':
    case 'd':
      fixer.diagnose();
      break;
    case 'verify':
    case 'v':
      fixer.verify();
      break;
    case 'guard':
    case 'g':
      fixer.createPreventionScript();
      break;
    default:
      showHelp();
  }
}

main();
