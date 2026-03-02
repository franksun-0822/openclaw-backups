#!/bin/bash
# OpenClaw 多技能批量安装脚本

set -e

SKILLS_DIR="$HOME/.openclaw/skills"
REPOS=(
    "https://github.com/EvoMap/evolver.git:evomap"
    "https://github.com/shimo-open/shimo-js-sdk.git:shimo"
)

echo "=========================================="
echo "🛠️ OpenClaw 技能批量安装"
echo "=========================================="
echo ""

mkdir -p "$SKILLS_DIR"

# 安装函数
install_skill() {
    local repo_url="$1"
    local skill_name="$2"
    local target_dir="$SKILLS_DIR/$skill_name"
    
    echo "📦 安装 $skill_name..."
    
    if [ -d "$target_dir/.git" ]; then
        echo "   更新现有安装..."
        cd "$target_dir"
        git pull --quiet 2>/dev/null || true
    else
        echo "   克隆仓库..."
        git clone --quiet "$repo_url" "$target_dir" || {
            echo "   ❌ 克隆失败: $repo_url"
            return 1
        }
    fi
    
    # 安装依赖
    cd "$target_dir"
    
    if [ -f "package.json" ]; then
        echo "   安装 npm 依赖..."
        npm install --quiet 2>&1 | tail -3
    fi
    
    if [ -f "requirements.txt" ]; then
        echo "   安装 pip 依赖..."
        pip3 install -q -r requirements.txt 2>&1 | tail -3
    fi
    
    echo "   ✅ $skill_name 安装完成"
    echo ""
}

# 安装技能列表
echo "🚀 开始安装技能..."
echo ""

for repo_info in "${REPOS[@]}"; do
    IFS=':' read -r url name <<< "$repo_info"
    install_skill "$url" "$name" || true
done

# 创建 SKILL.md 模板
create_skill_md() {
    local skill_name="$1"
    local target_dir="$SKILLS_DIR/$skill_name"
    
    cat > "$target_dir/SKILL.md" <> EOF
# $skill_name Skill

## 安装

\`\`\`bash
cd ~/.openclaw/skills/$skill_name
# 安装依赖
\`\`\`

## 使用

\`\`\`bash
$skill_name [命令]
\`\`\`

## 配置

在 \`~/.openclaw/.env\` 中添加配置。
EOF
}

# 为每个技能创建 SKILL.md
for repo_info in "${REPOS[@]}"; do
    IFS=':' read -r url name <<< "$repo_info"
    if [ -d "$SKILLS_DIR/$name" ] && [ ! -f "$SKILLS_DIR/$name/SKILL.md" ]; then
        create_skill_md "$name"
    fi
done

echo "=========================================="
echo "✅ 技能安装完成"
echo "=========================================="
echo ""
echo "📂 安装路径: $SKILLS_DIR"
echo ""
echo "已安装技能:"
ls -1 "$SKILLS_DIR" | while read skill; do
    if [ -d "$SKILLS_DIR/$skill" ]; then
        echo "  ✅ $skill"
    fi
done
echo ""
