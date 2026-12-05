# encoding: utf-8

import os
import re
from pathlib import Path
from urllib.parse import quote

# 排除目录
EXCLUDE_DIRS = {
    ".git",
    "docs",
    ".vscode",
    ".circleci",
    "site",
    ".github",
    "assets",
    "test-gh-pages",
    ".codegraph",
    ".claude",
    ".omo",
    ".zcode",
}

# README 文件名集合
README_MD = {"README.md", "readme.md", "index.md", "README.MD"}

# GitHub Raw URL
BIN_URL_PREFIX = "https://github.com/Tuning-Luna/HFUT_XC_Study_Things/raw/main"

# 文件类型图标
FILE_ICONS = {
    # Office
    ".ppt": "📊",
    ".pptx": "📊",
    ".doc": "📝",
    ".docx": "📝",
    ".xls": "📈",
    ".xlsx": "📈",
    # PDF / 文本
    ".pdf": "📕",
    ".txt": "📄",
    ".md": "📖",
    # 图片
    ".png": "🖼️",
    ".jpg": "🖼️",
    ".jpeg": "🖼️",
    ".gif": "🖼️",
    ".svg": "🖼️",
    # 压缩文件
    ".zip": "📦",
    ".rar": "📦",
    ".7z": "📦",
    # 代码
    ".py": "🐍",
    ".java": "☕",
    ".c": "💻",
    ".cpp": "💻",
    ".js": "💻",
    ".ts": "💻",
    ".html": "🌐",
    ".css": "🎨",
    ".sql": "🗄️",
}


def escape_markdown(text: str) -> str:
    """转义 Markdown 中具有特殊含义的字符。"""
    return re.sub(
        r"([\\`*_{}\[\]()#+\-.!|>])",
        r"\\\1",
        text,
    )


def get_file_icon(filename: str) -> str:
    """根据文件扩展名获取图标。"""
    suffix = Path(filename).suffix.lower()
    return FILE_ICONS.get(suffix, "📄")


def get_file_url(relative_path: Path) -> str:
    """生成 GitHub Raw 文件链接。"""
    encoded_path = quote(relative_path.as_posix(), safe="/")
    return f"{BIN_URL_PREFIX}/{encoded_path}"


def list_files(course: str) -> tuple[str, str]:
    """
    扫描课程目录，生成 Material for MkDocs 卡片式文件列表。

    参数:
        course: 课程目录名称

    返回:
        tuple[str, str]:
            - filelist_texts: Markdown 文件列表
            - readme_path: 课程根目录 README 路径
    """
    course_path = Path(course)

    # 一级目录 -> 二级目录 -> 文件列表
    groups: dict[str, dict[str, list[Path]]] = {}

    readme_path = ""

    for root, dirs, files in os.walk(course_path):
        # 排除不需要扫描的目录
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDE_DIRS)
        files.sort()

        current_path = Path(root)
        relative_dir = current_path.relative_to(course_path)

        # 只在课程根目录寻找 README
        if relative_dir == Path("."):
            for filename in README_MD:
                candidate = current_path / filename
                if candidate.is_file():
                    readme_path = str(candidate)
                    break

        # 确定卡片分组
        if relative_dir == Path("."):
            category = "根目录文件"
            subfolder = ""
        else:
            category = relative_dir.parts[0]

            if len(relative_dir.parts) > 1:
                subfolder = relative_dir.as_posix()
            else:
                subfolder = ""

        groups.setdefault(category, {})
        groups[category].setdefault(subfolder, [])

        for filename in files:
            if filename in README_MD:
                continue

            file_path = current_path / filename
            groups[category][subfolder].append(file_path)

    # 开始生成 Markdown
    lines = [
        "## 📚 课程资料下载",
        "",
        '<div class="grid cards" markdown>',
        "",
    ]

    for category, folders in groups.items():
        file_count = sum(len(files) for files in folders.values())

        # 卡片标题
        lines.append(f"- **📁 {escape_markdown(category)}** ({file_count} 个文件)")
        lines.append("")
        lines.append("    ---")
        lines.append("")

        has_files = False

        for folder, files in folders.items():
            # 显示子目录名称
            if folder:
                display_folder = Path(folder).relative_to(category).as_posix() if Path(folder).parts != (category,) else ""

                if display_folder:
                    lines.append(f"    **📂 {escape_markdown(display_folder)}**")
                    lines.append("")

            for file_path in files:
                relative_path = file_path.relative_to(course_path)

                filename = escape_markdown(file_path.name)
                icon = get_file_icon(file_path.name)
                url = get_file_url(relative_path)

                lines.append(f"    - {icon} [{filename}]({url})")

                has_files = True

            if files:
                lines.append("")

        if not has_files:
            lines.append("    暂无文件")
            lines.append("")

    lines.append("</div>")

    return "\n".join(lines) + "\n", readme_path


def generate_md(
    course: str,
    filelist_texts: str,
    readme_path: str,
) -> None:
    """
    将课程 README 和文件列表合并，生成 MkDocs 页面。
    """
    docs_dir = Path("docs")
    docs_dir.mkdir(parents=True, exist_ok=True)

    final_texts = []

    # 保留原有 README 内容
    if readme_path:
        readme_content = Path(readme_path).read_text(encoding="utf-8").rstrip()

        if readme_content:
            final_texts.append(readme_content)

    # 添加卡片式文件列表
    final_texts.append(filelist_texts)

    out_path = docs_dir / f"{course}.md"
    out_path.write_text(
        "\n\n".join(final_texts),
        encoding="utf-8",
    )

    print(f"  ✓ {course}")


if __name__ == "__main__":
    courses = sorted(d for d in os.listdir(".") if os.path.isdir(d) and d not in EXCLUDE_DIRS)

    if not courses:
        print("没有发现课程目录，请在仓库根目录运行脚本。")
        raise SystemExit(1)

    print(f"发现 {len(courses)} 个课程目录，开始生成文档...")

    for course in courses:
        filelist_texts, readme_path = list_files(course)
        generate_md(course, filelist_texts, readme_path)

    print("全部生成完成！")
