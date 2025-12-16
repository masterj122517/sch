#!/usr/bin/env python3
"""
Schedule CLI Tool - 创建和管理日程文件
"""
import os
import sys
from datetime import datetime
from pathlib import Path
import argparse

try:
    from rich.console import Console
    from rich.prompt import Prompt
    from rich.panel import Panel
    from rich import print as rprint
except ImportError:
    print("错误: 请先安装依赖: pip install rich")
    sys.exit(1)

# 模板定义
TEMPLATES = {
    "working": {
        "name": "工作日程",
        "description": "用于记录工作相关的任务和计划",
        "icon": "💼"
    },
    "learning": {
        "name": "学习日程",
        "description": "用于记录学习内容和进度",
        "icon": "📚"
    },
    "reinforcement": {
        "name": "强化复习",
        "description": "用于记录需要复习和强化的内容",
        "icon": "🔄"
    }
}

def get_schedule_dir(template_name=None):
    """获取 Schedule 目录路径"""
    home = Path.home()
    schedule_dir = home / "Schedule"
    schedule_dir.mkdir(exist_ok=True)
    
    # 如果有模板名称，返回对应的子文件夹
    if template_name and template_name in TEMPLATES:
        template_dir = schedule_dir / template_name
        template_dir.mkdir(exist_ok=True)
        return template_dir
    
    return schedule_dir

def get_template_content(template_name):
    """获取模板内容"""
    # 按优先级查找模板文件
    possible_locations = [
        # 1. 用户配置目录（最高优先级）
        Path.home() / ".config" / "sch" / "templates" / f"{template_name}.md",
        Path.home() / ".local" / "share" / "sch" / "templates" / f"{template_name}.md",
        # 2. 脚本所在目录（开发环境或安装目录）
        Path(__file__).parent / "templates" / f"{template_name}.md",
        # 3. 项目目录（如果从项目目录运行）
        Path(__file__).parent.parent / "templates" / f"{template_name}.md" if Path(__file__).parent.name == "bin" else None,
    ]
    
    # 移除 None 值
    possible_locations = [loc for loc in possible_locations if loc is not None]
    
    # 查找第一个存在的模板文件
    for template_file in possible_locations:
        if template_file.exists():
            try:
                return template_file.read_text(encoding='utf-8')
            except Exception as e:
                # 如果读取失败，继续尝试下一个位置
                continue
    
    # 如果所有位置都找不到，返回默认模板
    return get_default_template(template_name)

def get_default_template(template_name):
    """获取默认模板内容"""
    templates = {
        "working": """# 工作日程 - {date}

## 今日目标
- [ ] 

## 任务列表
- [ ] 

## 会议记录
- 

## 笔记
- 

## 总结
- 
""",
        "learning": """# 学习日程 - {date}

## 学习主题
- 

## 学习内容
- 

## 重点笔记
- 

## 实践练习
- [ ] 

## 复习要点
- 

## 明日计划
- 
""",
        "reinforcement": """# 强化复习 - {date}

## 复习主题
- 

## 需要强化的内容
- 

## 复习方法
- 

## 练习题目
- [ ] 

## 掌握程度
- [ ] 完全掌握
- [ ] 需要继续练习
- [ ] 需要重新学习

## 复习总结
- 
"""
    }
    return templates.get(template_name, templates["working"])

def sanitize_filename(name):
    """清理文件名，移除不安全的字符"""
    import re
    # 移除或替换不安全的字符
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    # 移除首尾空格
    name = name.strip()
    # 如果为空，使用默认名称
    if not name:
        name = "schedule"
    return name

def create_schedule_file(template_name, name=None, date_str=None):
    """创建日程文件"""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 如果没有提供名字，使用默认名字
    if not name:
        name = "schedule"
    
    # 清理文件名
    name = sanitize_filename(name)
    
    # 获取对应模板的子文件夹
    schedule_dir = get_schedule_dir(template_name)
    filename = f"{name}_{date_str}.md"
    filepath = schedule_dir / filename
    
    # 如果文件已存在，询问是否覆盖
    if filepath.exists():
        console = Console()
        overwrite = Prompt.ask(
            f"文件 {filename} 已存在，是否覆盖？",
            choices=["y", "n"],
            default="n"
        )
        if overwrite.lower() != "y":
            console.print("[yellow]已取消创建[/yellow]")
            return None
    
    # 获取模板内容并填充日期
    template_content = get_template_content(template_name)
    content = template_content.format(date=date_str)
    
    # 写入文件
    filepath.write_text(content, encoding='utf-8')
    
    return filepath

def interactive_select_template():
    """交互式选择模板"""
    console = Console()
    
    # 显示欢迎信息
    console.print(Panel.fit(
        "[bold cyan]📅 Schedule CLI Tool[/bold cyan]\n\n"
        "选择一个模板来创建新的日程文件:",
        border_style="cyan"
    ))
    
    # 显示模板选项
    options = []
    for key, info in TEMPLATES.items():
        options.append(f"{info['icon']} {info['name']} - {info['description']}")
    
    # 让用户选择
    choice = Prompt.ask(
        "\n请选择模板",
        choices=[str(i+1) for i in range(len(TEMPLATES))],
        default="1"
    )
    
    template_keys = list(TEMPLATES.keys())
    selected_template = template_keys[int(choice) - 1]
    
    return selected_template

def interactive_get_name():
    """交互式获取文件名"""
    console = Console()
    name = Prompt.ask(
        "\n请输入文件名（将作为文件名的前置）",
        default=""
    )
    return name.strip() if name else None

def list_recent_files(limit=10):
    """列出最近的文件"""
    schedule_dir = get_schedule_dir()
    # 在所有子文件夹中搜索
    files = []
    for template_name in TEMPLATES.keys():
        template_dir = schedule_dir / template_name
        if template_dir.exists():
            files.extend(template_dir.glob("*.md"))
    
    # 按修改时间排序
    files = sorted(
        files,
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )[:limit]
    
    return files

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Schedule CLI Tool - 创建和管理日程文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  sch                    # 交互式选择模板创建文件
  sch -t working         # 直接使用 working 模板
  sch -t learning -n "Vibe coding" -d 2024-01-15  # 指定模板、名字和日期
  sch -l                 # 列出最近的文件
        """
    )
    
    parser.add_argument(
        "-t", "--template",
        choices=list(TEMPLATES.keys()),
        help="直接指定模板（working, learning, reinforcement）"
    )
    parser.add_argument(
        "-d", "--date",
        help="指定日期 (格式: YYYY-MM-DD)，默认为今天"
    )
    parser.add_argument(
        "-l", "--list",
        action="store_true",
        help="列出最近的文件"
    )
    parser.add_argument(
        "-o", "--open",
        action="store_true",
        help="创建后自动打开文件（需要配置编辑器）"
    )
    parser.add_argument(
        "-n", "--name",
        help="文件名（将作为文件名的前置，例如: 'Vibe coding a dfjaldjf'）"
    )
    
    args = parser.parse_args()
    
    console = Console()
    
    # 列出文件
    if args.list:
        files = list_recent_files()
        if not files:
            console.print("[yellow]没有找到任何文件[/yellow]")
            return
        
        console.print("\n[bold cyan]最近的文件:[/bold cyan]\n")
        for i, file in enumerate(files, 1):
            rel_path = file.relative_to(Path.home())
            console.print(f"  {i}. {rel_path}")
        return
    
    # 选择模板
    if args.template:
        template_name = args.template
    else:
        template_name = interactive_select_template()
    
    # 获取文件名
    if args.name:
        name = args.name
    else:
        name = interactive_get_name()
    
    # 创建文件
    filepath = create_schedule_file(template_name, name, args.date)
    
    if filepath:
        rel_path = filepath.relative_to(Path.home())
        console.print(f"\n[green]✓[/green] 文件已创建: [cyan]{rel_path}[/cyan]")
        
        if args.open:
            # 尝试打开文件
            editor = os.environ.get("EDITOR", "nvim")
            os.system(f"{editor} {filepath}")
        else:
            console.print(f"\n[dim]提示: 使用 'sch -l' 查看最近的文件[/dim]")
            console.print(f"[dim]提示: 使用 'sch -o -t {template_name} -n 文件名' 创建并自动打开[/dim]")

if __name__ == "__main__":
    main()

