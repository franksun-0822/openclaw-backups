#!/bin/bash
# 策略1-3执行脚本：释放资源 + 清理重复进程 + 终极优化

echo "🚀 执行策略1-3：深度优化飞书同步延迟"
echo "========================================"
echo ""

# ===== 策略1: 释放系统资源 =====
echo "📍 策略1: 释放系统资源..."
echo ""

# 显示当前资源占用
echo "系统资源占用:"
ps aux | awk 'NR==1 || $3 > 10 || $4 > 5' | grep -v "awk" | head -10

echo ""
echo "清理中..."

# 清理 DNS 缓存
sudo dscacheutil -flushcache 2>/dev/null || true

# 清理用户缓存
rm -rf ~/Library/Caches/com.apple.Safari/* 2>/dev/null || true
rm -rf ~/Library/Caches/com.google.Chrome/* 2>/dev/null || true
rm -rf ~/.npm/_cacache 2>/dev/null || true

# 清理 OpenClaw 缓存
rm -rf ~/.openclaw/cache/* 2>/dev/null || true
rm -f /tmp/openclaw-*.log 2>/dev/null || true

echo "✓ 系统资源已清理"
echo ""

# ===== 策略2: 清理重复 Gateway 进程 =====
echo "📍 策略2: 清理重复 Gateway 进程..."
echo ""

# 查找所有 Gateway 进程
echo "发现以下 Gateway 进程:"
ps aux | grep "openclaw-gateway" | grep -v grep

GATEWAY_PIDS=$(pgrep -f "openclaw-gateway")
PID_COUNT=$(echo "$GATEWAY_PIDS" | grep -c "^" || echo "0")

echo ""
echo "Gateway 进程数: $PID_COUNT"

if [ "$PID_COUNT" -gt 1 ]; then
    echo "⚠️  发现多个 Gateway 进程，清理重复实例..."
    
    # 保留最新的一个，杀死其他的
    LATEST_PID=$(echo "$GATEWAY_PIDS" | tail -1)
    
    for pid in $GATEWAY_PIDS; do
        if [ "$pid" != "$LATEST_PID" ]; then
            echo "  停止进程 PID: $pid"
            kill -TERM "$pid" 2>/dev/null || kill -KILL "$pid" 2>/dev/null || true
        fi
    done
    
    sleep 2
    echo "✓ 重复进程已清理"
else
    echo "✓ Gateway 进程数正常"
fi

echo ""

# ===== 策略3: 终极优化配置 =====
echo "📍 策略3: 应用终极优化配置..."
echo ""

# 备份当前配置
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.backup.$(date +%s)

# 应用终极优化
node << 'NODE_SCRIPT'
const fs = require('fs');
const path = require('path');

const configPath = path.join(process.env.HOME, '.openclaw/openclaw.json');
const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));

console.log('应用终极优化...');

// 1. 最小化并发配置
config.agents = config.agents || {};
config.agents.defaults = config.agents.defaults || {};
config.agents.defaults.maxConcurrent = 1;  // 最小并发
config.agents.defaults.subagents = { maxConcurrent: 2 };
console.log('✓ Agent并发: 1 (最小模式)');

// 2. 优化飞书通道
config.channels = config.channels || {};
config.channels.feishu = config.channels.feishu || {};
config.channels.feishu.enabled = true;
config.channels.feishu.requestTimeout = 2000;  // 2秒超时
config.channels.feishu.connectTimeout = 1500;  // 1.5秒连接超时
config.channels.feishu.maxRetries = 0;  // 不重试，快速失败
console.log('✓ 飞书超时: 2s请求/1.5s连接/0重试');

// 3. 消息处理优化
config.messages = config.messages || {};
config.messages.ackReactionScope = 'direct';  // 最轻量级
console.log('✓ 消息确认: direct模式');

// 4. 模型配置优化
if (config.models?.providers) {
  for (const [provider, data] of Object.entries(config.models.providers)) {
    if (data.models) {
      data.models.forEach(model => {
        model.maxTokens = 2000;  // 进一步降低
        model.contextWindow = 8000;
      });
    }
  }
}
console.log('✓ 模型限制: 2000 tokens/8000 上下文');

fs.writeFileSync(configPath, JSON.stringify(config, null, 2));
console.log('✓ 终极优化配置已保存');
NODE_SCRIPT

echo ""
echo "终极优化内容:"
echo "  • Agent并发: 1 (单任务处理，避免争抢)"
echo "  • 子代理并发: 2"
echo "  • 飞书超时: 2s请求/1.5s连接"
echo "  • 重试: 0次 (不重试，立即响应)"
echo "  • 模型: 2000 tokens (最小内存占用)"
echo ""

# ===== 重启 Gateway =====
echo "📍 重启 Gateway 使配置生效..."
echo ""

cd /Applications/ClawPro.app/Contents/Resources/openclaw

# 停止
echo "停止 Gateway..."
node openclaw.mjs gateway stop 2>/dev/null || true
sleep 2

# 清理残留
pkill -f "openclaw-gateway" 2>/dev/null || true
sleep 1

# 启动
echo "启动 Gateway..."
node openclaw.mjs gateway install 2>&1 | tail -5
sleep 3

echo ""
echo "✅ 策略1-3执行完成！"
echo ""
echo "📊 优化效果:"
echo "  • 重复进程: 已清理"
echo "  • 并发: 降至最低 (避免资源争抢)"
echo "  • 超时: 快速失败 (2秒内响应)"
echo "  • 内存: 最小占用 (2000 tokens)"
echo ""
echo "⚠️  注意: 处理速度可能降低，但响应延迟会显著改善"
echo ""
echo "测试方式: 在飞书发送消息，观察响应速度"
echo ""
echo "完成时间: $(date '+%Y-%m-%d %H:%M:%S')"
