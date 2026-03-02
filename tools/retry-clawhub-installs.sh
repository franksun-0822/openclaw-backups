#!/bin/bash
# retry-clawhub-installs.sh - 自动重试安装等待中的 Skills (修复版)

LOG_FILE="/Users/sunhongliang/.openclaw/workspace/logs/clawhub-retry.log"
mkdir -p "$(dirname $LOG_FILE)"

echo "[$(date)] 开始重试 ClawHub 安装..." | tee -a $LOG_FILE

cd /Users/sunhongliang/.openclaw/workspace

# 安装 QMD
if [ ! -d "skills/qmd/.clawhub" ]; then
  echo "[$(date)] 尝试安装 QMD..." | tee -a $LOG_FILE
  OUTPUT=$(clawhub install qmd --dir skills --force 2>&1)
  echo "$OUTPUT" | tee -a $LOG_FILE
  if echo "$OUTPUT" | grep -q "✔ OK. Installed"; then
    echo "[$(date)] ✅ QMD 安装成功" | tee -a $LOG_FILE
  else
    echo "[$(date)] ❌ QMD 安装失败 (可能是速率限制)" | tee -a $LOG_FILE
  fi
else
  echo "[$(date)] ℹ️ QMD 已存在，跳过" | tee -a $LOG_FILE
fi

# 安装 Prompt Guard
if [ ! -d "skills/prompt-injection-guard/.clawhub" ]; then
  echo "[$(date)] 尝试安装 Prompt Guard..." | tee -a $LOG_FILE
  OUTPUT=$(clawhub install prompt-injection-guard --dir skills --force 2>&1)
  echo "$OUTPUT" | tee -a $LOG_FILE
  if echo "$OUTPUT" | grep -q "✔ OK. Installed"; then
    echo "[$(date)] ✅ Prompt Guard 安装成功" | tee -a $LOG_FILE
  else
    echo "[$(date)] ❌ Prompt Guard 安装失败 (可能是速率限制)" | tee -a $LOG_FILE
  fi
else
  echo "[$(date)] ℹ️ Prompt Guard 已存在，跳过" | tee -a $LOG_FILE
fi

# 安装 Memory Hygiene
if [ ! -d "skills/memory-hygiene/.clawhub" ]; then
  echo "[$(date)] 尝试安装 Memory Hygiene..." | tee -a $LOG_FILE
  OUTPUT=$(clawhub install memory-hygiene --dir skills --force 2>&1)
  echo "$OUTPUT" | tee -a $LOG_FILE
  if echo "$OUTPUT" | grep -q "✔ OK. Installed"; then
    echo "[$(date)] ✅ Memory Hygiene 安装成功" | tee -a $LOG_FILE
  else
    echo "[$(date)] ❌ Memory Hygiene 安装失败 (可能是速率限制)" | tee -a $LOG_FILE
  fi
else
  echo "[$(date)] ℹ️ Memory Hygiene 已存在，跳过" | tee -a $LOG_FILE
fi

# 安装 Tavily Search
if [ ! -d "skills/tavily-search/.clawhub" ]; then
  echo "[$(date)] 尝试安装 Tavily Search..." | tee -a $LOG_FILE
  OUTPUT=$(clawhub install tavily-search --dir skills 2>&1)
  echo "$OUTPUT" | tee -a $LOG_FILE
  if echo "$OUTPUT" | grep -q "✔ OK. Installed"; then
    echo "[$(date)] ✅ Tavily Search 安装成功" | tee -a $LOG_FILE
  else
    echo "[$(date)] ❌ Tavily Search 安装失败 (可能是速率限制)" | tee -a $LOG_FILE
  fi
else
  echo "[$(date)] ℹ️ Tavily Search 已存在，跳过" | tee -a $LOG_FILE
fi

# 安装 ACP Channel Skill
if [ ! -d "skills/openclaw-acp-channel-skill/.clawhub" ]; then
  echo "[$(date)] 尝试安装 ACP Channel Skill..." | tee -a $LOG_FILE
  OUTPUT=$(clawhub install openclaw-acp-channel-skill --dir skills --force 2>&1)
  echo "$OUTPUT" | tee -a $LOG_FILE
  if echo "$OUTPUT" | grep -q "✔ OK. Installed"; then
    echo "[$(date)] ✅ ACP Channel Skill 安装成功" | tee -a $LOG_FILE
  else
    echo "[$(date)] ❌ ACP Channel Skill 安装失败 (可能是速率限制)" | tee -a $LOG_FILE
  fi
else
  echo "[$(date)] ℹ️ ACP Channel Skill 已存在，跳过" | tee -a $LOG_FILE
fi

echo "[$(date)] 重试完成" | tee -a $LOG_FILE
