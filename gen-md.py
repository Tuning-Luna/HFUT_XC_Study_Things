# encoding: utf-8
"""生成 MkDocs 课程文档：读取课程 README 与目录结构，输出 docs/<课程>.md。"""
from __future__ import annotations

from pathlib import Path

from scripts.coursegen.renderer import render_course_page
from scripts.coursegen.scanner import discover_courses, scan_course

ROOT = Path(__file__).resolve().parent
DOCS_DIR = ROOT / "docs"


def main() -> None:
    courses = discover_courses(ROOT)
    if not courses:
        print("没有发现课程目录（排除隐藏目录与非课程目录后）。请在仓库根目录运行脚本。")
        return

    DOCS_DIR.mkdir(exist_ok=True)
    # 清理上一次构建遗留的生成页面，避免已删除课程留下孤立文档
    for old_page in DOCS_DIR.glob("*.md"):
        old_page.unlink()
    print(f"发现 {len(courses)} 个课程目录，开始生成文档...")
    for name in courses:
        course = scan_course(ROOT / name, ROOT)
        out_path = DOCS_DIR / f"{name}.md"
        out_path.write_text(render_course_page(course), encoding="utf-8", newline="\n")
        print(f"  ✓ {name}（{course.file_count} 个文件）")
    print("全部生成完成！")


if __name__ == "__main__":
    main()
