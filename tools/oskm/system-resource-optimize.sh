#!/bin/bash
# OpenClaw 系统资源优化脚本
# 解决高 CPU 和内存不足导致的延迟问题

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${BLUE}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     系统资源优化 - 解决高负载导致的延迟                          ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# ===== 步骤 1: 清理系统缓存 =====
echo -e "${CYAN}[1/6] 清理系统缓存...${NC}"

# 清理 DNS 缓存
sudo dscacheutil -flushcache 2>/dev/null || true

# 清理内存缓存（仅限有权限的情况）
sudo purge 2>/dev/null || echo -e "${YELLOW}⚠ 无法执行 purge（需要 sudo）${NC}"

# 清理 Node 缓存
rm -rf ~/.npm/_cacache 2>/dev/null || true

# 清理临时文件
rm -rf /tmp/openclaw-* 2>/dev/null || true
rm -rf ~/.openclaw/cache/* 2>/dev/null || true

echo -e "${GREEN}✓ 系统缓存已清理${NC}"

# ===== 步骤 2: 优化 OpenClaw 配置（低资源模式） =====
echo -e "${CYAN}[2/6] 应用低资源模式配置...${NC}"

cat > ~/.openclaw/config/low-resource-mode.json << 'EOF'
{
  "mode": "low-resource",
  "description": "针对高负载/低内存环境的优化配置",
  "optimizations": {
    "reduceMemory": true,
    "reduceCPU": true,
    "fastFail": true
  }
}
EOF

# 修改主配置以减少资源占用
node << 'NODE_SCRIPT'
const fs = require('fs');
const path = require('path');

const configPath = path.join(process.env.HOME, '.openclaw/openclaw.json');
const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));

// 降低并发以减少 CPU/内存占用
if (config.agents?.defaults) {
  config.agents.defaults.maxConcurrent = 2;  // 从 6 降到 2
  console.log('✓ Agent 并发: 6 → 2');
}

if (config.agents?.defaults?.subagents) {
  config.agents.defaults.subagents.maxConcurrent = 3;  // 从 10 降到 3
  console.log('✓ 子代理并发: 10 → 3');
}

// 减少模型上下文窗口（如果支持）
if (config.models?.providers) {
  for (const [provider, data] of Object.entries(config.models.providers)) {
    if (data.models) {
      data.models.forEach(model => {
        if (model.maxTokens > 4000) {
          model.maxTokens = 4000;  // 限制最大 token
          console.log(`✓ ${provider}/${model.id} maxTokens 限制为 4000`);
        }
      });
    }
  }
}

fs.writeFileSync(configPath, JSON.stringify(config, null, 2));
console.log('✓ 低资源模式配置已应用');
NODE_SCRIPT

echo -e "${GREEN}✓ 配置已优化为低资源模式${NC}"

# ===== 步骤 3: 优化日志 =====
echo -e "${CYAN}[3/6] 优化日志配置...${NC}"

# 清理旧日志
rm -f /tmp/openclaw/openclaw-*.log 2>/dev/null || true
rm -f ~/.openclaw/logs/gateway.log 2>/dev/null || true
rm -f ~/.openclaw/logs/gateway.err.log 2>/dev/null || true

# 设置日志轮转
cat > ~/.openclaw/config/logrotate.conf << 'EOF'
# OpenClaw 日志轮转配置
/var/log/openclaw/*.log {
    daily
    rotate 3
    compress
    missingok
    notifempty
    create 644
}
EOF

echo -e "${GREEN}✓ 日志已清理和优化${NC}"

# ===== 步骤 4: 系统级优化 =====
echo -e "${CYAN}[4/6] 应用系统级优化...${NC}"

# 增加文件描述符限制
cat > ~/.openclaw/config/limits.sh << 'EOF'
#!/bin/bash
# 增加资源限制
ulimit -n 1024
ulimit -u 512
EOF

chmod +x ~/.openclaw/config/limits.sh

# 优化进程优先级（如果可能）
echo -e "${YELLOW}提示: 可以通过以下命令降低 OpenClaw 优先级${NC}"
echo "  sudo renice +10 \$(pgrep -f openclaw-gateway)"

echo -e "${GREEN}✓ 系统优化配置已创建${NC}"

# ===== 步骤 5: 重启 Gateway 以应用配置 =====
echo -e "${CYAN}[5/6] 准备重启 Gateway...${NC}"

echo -e "${YELLOW}Gateway 将在下一步重启以应用新配置${NC}"

# ===== 步骤 6: 创建监控脚本 =====
echo -e "${CYAN}[6/6] 创建资源监控脚本...${NC}"

cat > ~/.openclaw/tools/resource-monitor.sh << 'EOF'
#!/bin/bash
# 资源监控脚本

echo "OpenClaw 资源监控"
echo "=================="
echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# CPU 和内存
echo "系统资源:"
CPU=$(ps -A -o %cpu | awk '{s+=$1} END {printf "%.1f", s}')
echo "  CPU 使用率: ${CPU}%"

MEMORY=$(vm_stat | awk '
  /Pages free/ { free = $3 }
  /Pages active/ { active = $3 }
  /Pages inactive/ { inactive = $3 }
  /Pages wired/ { wired = $3 }
  END {
    total = (active + inactive + wired) * 4096 / 1024 / 1024
    free_mb = free * 4096 / 1024 / 1024
    printf "%.0f MB used, %.0f MB free\n", total, free_mb
  }'
)
echo "  内存: $MEMORY"

# OpenClaw 进程
echo ""
echo "OpenClaw 进程:"
ps aux | grep -E "openclaw|PID" | grep -v grep | head -5

# 建议
CPU_NUM=$(echo "$CPU" | cut -d. -f1)
if [ "$CPU_NUM" -gt 80 ]; then
  echo ""
  echo "⚠️  CPU 使用率过高，建议:"
  echo "  1. 关闭不必要的应用"
  echo "  2. 重启 Gateway: oskm-restart-gateway"
  echo "  3. 降低 Agent 并发数"
fi

echo ""
echo "优化命令:"
echo "  ~/.openclaw/workspace/tools/oskm/system-resource-optimize.sh"
EOF

chmod +x ~/.openclaw/tools/resource-monitor.sh
ln -sf ~/.openclaw/tools/resource-monitor.sh ~/.local/bin/claw-resources 2>/dev/null || true

echo -e "${GREEN}✓ 监控脚本已创建${NC}"

# ===== 完成 =====
echo ""
echo -e "${GREEN}✅ 系统资源优化完成！${NC}"
echo ""
echo -e "${BLUE}📋 优化内容:${NC}"
echo "  • 系统缓存已清理"
echo "  • Agent 并发: 6 → 2"
echo "  • 子代理并发: 10 → 3"
echo "  • 模型 maxTokens 限制为 4000"
echo "  • 日志已清理和轮转配置"
echo ""
echo -e "${YELLOW}⚠️  重要: 需要重启 Gateway 使配置生效${NC}"
echo ""
echo -e "${CYAN}重启命令:${NC}"
echo "  cd /Applications/ClawPro.app/Contents/Resources/openclaw"
echo "  node openclaw.mjs gateway stop"
echo "  node openclaw.mjs gateway start"
echo ""
echo -e "${CYAN}监控资源:${NC}"
echo "  claw-resources"
echo ""
echo -e "${GREEN}完成时间: $(date '+%Y-%m-%d %H:%M:%S')${NC}"
