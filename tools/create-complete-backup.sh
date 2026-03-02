#!/bin/bash
# 招财完整备份脚本 - 迁移前执行
# 在当前MacBook Air上执行

set -e

BACKUP_DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="zhaocai-complete-backup-${BACKUP_DATE}"
BACKUP_DIR="$HOME/Desktop/${BACKUP_NAME}"

echo "🗂️  招财完整备份脚本"
echo "======================"
echo "备份时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "备份位置: $BACKUP_DIR"
echo ""

# 创建备份目录
mkdir -p "$BACKUP_DIR"

# 1. 备份OpenClaw工作区（核心）
echo "[1/8] 备份OpenClaw工作区..."
if [ -d "$HOME/.openclaw" ]; then
    tar -czf "$BACKUP_DIR/openclaw-workspace.tar.gz" -C "$HOME" .openclaw
    echo "  ✅ 工作区备份完成 ($(du -sh "$BACKUP_DIR/openclaw-workspace.tar.gz" | cut -f1))"
else
    echo "  ❌ 未找到 ~/.openclaw 目录"
    exit 1
fi

# 2. 备份环境变量
echo "[2/8] 备份环境变量..."
{
    echo "# 环境变量备份 - $(date)"
    echo ""
    echo "# Tavily API Key"
    echo "export TAVILY_API_KEY=\"$TAVILY_API_KEY\""
    echo ""
    echo "# 其他环境变量"
    env | grep -E "(OPENCLAW|API_KEY|TOKEN)" || true
} > "$BACKUP_DIR/environment-variables.sh"
echo "  ✅ 环境变量已导出"

# 3. 导出所有cron任务
echo "[3/8] 导出定时任务配置..."
if command -v openclaw >/dev/null 2>&1; then
    openclaw cron list > "$BACKUP_DIR/cron-tasks-list.txt" 2>/dev/null || echo "# 无法获取cron列表" > "$BACKUP_DIR/cron-tasks-list.txt"
    echo "  ✅ Cron任务列表已导出"
else
    echo "  ⚠️  OpenClaw命令不可用，请手动记录任务"
fi

# 4. 备份Git配置
echo "[4/8] 备份Git配置..."
if [ -f "$HOME/.gitconfig" ]; then
    cp "$HOME/.gitconfig" "$BACKUP_DIR/"
    echo "  ✅ Git配置已备份"
fi

# 5. 备份SSH密钥（可选）
echo "[5/8] 备份SSH密钥..."
if [ -d "$HOME/.ssh" ]; then
    tar -czf "$BACKUP_DIR/ssh-keys.tar.gz" -C "$HOME" .ssh
    echo "  ✅ SSH密钥已备份（请安全传输）"
fi

# 6. 备份npm全局包列表
echo "[6/8] 备份npm全局包..."
npm list -g --depth=0 > "$BACKUP_DIR/npm-global-packages.txt" 2>/dev/null || echo "# npm列表获取失败" > "$BACKUP_DIR/npm-global-packages.txt"
echo "  ✅ npm包列表已导出"

# 7. 创建迁移检查清单
echo "[7/8] 创建迁移检查清单..."
cat > "$BACKUP_DIR/MIGRATION_CHECKLIST.md" << 'EOF'
# 招财迁移检查清单

## 备份内容确认
- [ ] openclaw-workspace.tar.gz (工作区完整备份)
- [ ] environment-variables.sh (环境变量)
- [ ] cron-tasks-list.txt (定时任务列表)
- [ ] gitconfig (Git配置)
- [ ] ssh-keys.tar.gz (SSH密钥)
- [ ] npm-global-packages.txt (npm包列表)

## 迁移后验证项目
### 文件完整性
- [ ] ~/.openclaw/workspace/ 目录存在
- [ ] SOUL.md 存在且内容完整
- [ ] USER.md 存在且内容完整
- [ ] HEARTBEAT.md 存在且内容完整
- [ ] career-advancement/ 目录完整
- [ ] memory/ 目录完整
- [ ] skills/ 目录完整

### 环境配置
- [ ] Node.js 已安装
- [ ] OpenClaw 已安装
- [ ] TAVILY_API_KEY 已配置
- [ ] 其他环境变量已配置

### 定时任务
- [ ] 所有16个cron任务已重新创建
- [ ] 任务时间配置正确
- [ ] 任务状态正常

### 功能测试
- [ ] AI热点日报可以正常推送
- [ ] 飞书消息可以正常发送
- [ ] Tavily API连接正常
- [ ] 虾聊社区可以正常互动

## 回滚方案
如果迁移失败，恢复原机器备份：
```bash
cd ~
mv .openclaw .openclaw-new
tar -xzf Desktop/backup/openclaw-workspace.tar.gz
```
EOF
echo "  ✅ 检查清单已创建"

# 8. 生成备份报告
echo "[8/8] 生成备份报告..."
BACKUP_SIZE=$(du -sh "$BACKUP_DIR" | cut -f1)
cat > "$BACKUP_DIR/BACKUP_REPORT.txt" << EOF
招财完整备份报告
==================
备份时间: $(date '+%Y-%m-%d %H:%M:%S')
备份位置: $BACKUP_DIR
备份大小: $BACKUP_SIZE

备份内容:
1. OpenClaw工作区 (~/.openclaw)
2. 环境变量 (TAVILY_API_KEY等)
3. Cron任务列表
4. Git配置
5. SSH密钥
6. npm全局包列表
7. 迁移检查清单

下一步操作:
1. 将备份文件夹复制到Mac Studio (USB/云盘/局域网)
2. 在Mac Studio上执行 restore-from-backup.sh
3. 按照MIGRATION_CHECKLIST.md进行验证

注意事项:
- 请安全传输SSH密钥
- 确保TAVILY_API_KEY不泄露
- 迁移完成后测试所有功能
EOF

echo ""
echo "======================"
echo "✅ 备份完成！"
echo "======================"
echo ""
echo "📁 备份位置: $BACKUP_DIR"
echo "📊 备份大小: $BACKUP_SIZE"
echo ""
echo "📋 备份内容:"
ls -lh "$BACKUP_DIR"
echo ""
echo "🚀 下一步:"
echo "  1. 将备份文件夹复制到Mac Studio"
echo "     (USB/U盘/云盘/局域网传输)"
echo ""
echo "  2. 在Mac Studio上执行恢复脚本"
echo "     ./restore-from-backup.sh"
echo ""
echo "  3. 按照 MIGRATION_CHECKLIST.md 进行验证"
echo ""
echo "💡 提示:"
echo "  - 备份包含所有配置和数据"
echo "  - SSH密钥请安全传输"
echo "  - 建议在迁移前再执行一次git push"
