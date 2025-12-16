#!/bin/bash

# Schedule CLI 安装脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$HOME/.local/bin"
SCHEDULE_DIR="$HOME/Schedule"

echo "📅 安装 Schedule CLI Tool..."

# 创建必要的目录
mkdir -p "$INSTALL_DIR"
mkdir -p "$SCHEDULE_DIR"

# 安装 Python 依赖
echo "📦 安装 Python 依赖..."
pip3 install -r "$SCRIPT_DIR/requirements.txt" --user

# 复制脚本并设置权限
echo "🔧 安装 CLI 工具..."
cp "$SCRIPT_DIR/sch.py" "$INSTALL_DIR/sch"
cp "$SCRIPT_DIR/tmux_sch.sh" "$INSTALL_DIR/tmux_sch.sh"
chmod +x "$INSTALL_DIR/sch"

# 复制模板文件到用户配置目录
echo "📝 安装模板文件..."
TEMPLATE_DIR="$HOME/.config/sch/templates"
mkdir -p "$TEMPLATE_DIR"
if [ -d "$SCRIPT_DIR/templates" ]; then
    cp -r "$SCRIPT_DIR/templates"/* "$TEMPLATE_DIR/"
    echo "✓ 模板文件已安装到 $TEMPLATE_DIR"
    echo "  你可以编辑这些文件来自定义模板"
fi

# 检查 PATH
if [[ ":$PATH:" != *":$INSTALL_DIR:"* ]]; then
    echo ""
    echo "⚠️  警告: $INSTALL_DIR 不在 PATH 中"
    echo "请将以下内容添加到 ~/.zshrc 或 ~/.bashrc:"
    echo ""
    echo "export PATH=\"\$HOME/.local/bin:\$PATH\""
    echo ""
    read -p "是否现在添加到 ~/.zshrc? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
        echo "✓ 已添加到 ~/.zshrc"
        echo "请运行: source ~/.zshrc"
    fi
fi

echo ""
echo "✅ 安装完成!"
echo ""
echo "使用方法:"
echo "  sch              # 交互式选择模板"
echo "  sch -t working   # 使用 working 模板"
echo "  sch -l           # 列出最近的文件"
echo ""

