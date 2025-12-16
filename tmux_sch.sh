#!/bin/bash

# Tmux 集成脚本 - 用于在 tmux 中快速选择并打开日程文件

# 确保 HOME 环境变量正确设置
if [ -z "$HOME" ]; then
    HOME=$(eval echo ~$USER)
fi

SCHEDULE_DIR="$HOME/Schedule"

# 列出最近的日程文件（按修改时间排序）
list_files() {
    # 使用 find 查找所有 .md 文件，然后使用 ls -t 按时间排序
    find "$SCHEDULE_DIR" -name "*.md" -type f -print0 | \
        xargs -0 ls -t | \
        head -20
}

# 使用 fzf 选择文件（如果可用）
if command -v fzf &> /dev/null; then
    # 使用 fzf，显示相对路径
    selected=$(list_files | while IFS= read -r file; do
        echo "${file#$SCHEDULE_DIR/}"
    done | fzf --height=40% --border --prompt="选择日程文件: ")
    
    if [ -n "$selected" ]; then
        filepath="$SCHEDULE_DIR/$selected"
    fi
else
    # 如果没有 fzf，使用简单的选择
    files=($(list_files))
    if [ ${#files[@]} -eq 0 ]; then
        if [ -n "$TMUX" ]; then
            tmux display-message "没有找到日程文件"
        else
            echo "没有找到日程文件"
        fi
        exit 1
    fi
    
    echo "选择文件:"
    for i in "${!files[@]}"; do
        rel_path="${files[i]#$SCHEDULE_DIR/}"
        echo "$((i+1)). $rel_path"
    done
    read -p "请输入编号: " choice
    filepath="${files[$((choice-1))]}"
fi

if [ -z "$filepath" ] || [ ! -f "$filepath" ]; then
    exit 1
fi

# 在 tmux 中打开文件
if [ -n "$TMUX" ]; then
    # 在 tmux 中，使用 tmux new-window 打开
    # 转义文件路径中的特殊字符
    escaped_filepath=$(printf '%q' "$filepath")
    tmux new-window -n "schedule" "nvim $escaped_filepath"
else
    # 不在 tmux 中，直接打开
    nvim "$filepath"
fi

