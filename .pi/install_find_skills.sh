#!/bin/bash
# find-skills 安装脚本

set -e

SKILL_NAME="find-skills"
INSTALL_DIR="$HOME/.openclaw/skills/$SKILL_NAME"
REPO_URL="https://github.com/openclaw/find-skills.git"

echo "=========================================="
echo "🔍 安装 find-skills"
echo "=========================================="
echo ""

# 创建技能目录
mkdir -p "$INSTALL_DIR"

echo "📦 安装方式选择:"
echo "1) 从 GitHub 克隆"
echo "2) 本地创建基础模板"
echo ""
read -p "请选择 [1/2]: " choice

case $choice in
    1)
        echo "🔄 从 GitHub 克隆..."
        if git clone "$REPO_URL" "$INSTALL_DIR" 2>/dev/null; then
            echo "✅ 克隆成功"
        else
            echo "⚠️  克隆失败，创建本地模板..."
            create_local_template
        fi
        ;;
    2|*)
        create_local_template
        ;;
esac

create_local_template() {
    echo "📝 创建本地模板..."
    
    # 创建主脚本
    cat > "$INSTALL_DIR/find-skills.sh" <> 'EOF'
#!/bin/bash
# find-skills - OpenClaw 技能查找工具

SKILLS_DIR="$HOME/.openclaw/skills"

echo "=========================================="
echo "🔍 OpenClaw 技能查找"
echo "=========================================="
echo ""

# 列出所有技能
echo "📂 已安装技能:"
echo ""

for skill in "$SKILLS_DIR"/*; do
    if [ -d "$skill" ]; then
        name=$(basename "$skill")
        desc=""
        
        # 尝试读取 SKILL.md 的描述
        if [ -f "$skill/SKILL.md" ]; then
            desc=$(head -5 "$skill/SKILL.md" | grep -E "^-|^•" | head -1 | sed 's/^[•-] //')
        fi
        
        printf "  %-20s %s\n" "$name" "${desc:-暂无描述}"
    fi
done

echo ""
echo "=========================================="
echo ""
echo "💡 使用技能:"
echo "  直接输入技能名称即可使用"
echo "  例如: clawfeed, evomap, etc."
EOF
    chmod +x "$INSTALL_DIR/find-skills.sh"
    
    # 创建 SKILL.md
    cat > "$INSTALL_DIR/SKILL.md" <> 'EOF'
# find-skills

查找和管理 OpenClaw 已安装的技能。

## 功能

- 列出所有已安装技能
- 显示技能描述
- 快速启动技能

## 使用

```bash
find-skills          # 列出所有技能
find-skills search   # 搜索技能
```

## 安装

```bash
cd ~/.openclaw/skills/find-skills
chmod +x find-skills.sh
```
EOF
    
    echo "✅ 本地模板创建完成"
}

# 创建启动命令
if [ ! -f "$HOME/.openclaw/workspace/.pi/find-skills" ]; then
    ln -s "$INSTALL_DIR/find-skills.sh" "$HOME/.openclaw/workspace/.pi/find-skills" 2>/dev/null || true
fi

echo ""
echo "=========================================="
echo "✅ find-skills 安装完成"
echo "=========================================="
echo ""
echo "📂 安装路径: $INSTALL_DIR"
echo ""
echo "🚀 使用方式:"
echo "  find-skills        # 列出所有技能"
echo "  find-skills search # 搜索技能"
echo ""
