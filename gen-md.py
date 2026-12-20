# encoding: utf-8
"""生成 MkDocs 文档：读取课程 README 与目录结构，输出 docs/<课程>.md 及首页 docs/index.md。"""
from __future__ import annotations

from pathlib import Path

from scripts.coursegen.renderer import render_course_page, render_home_overview
from scripts.coursegen.scanner import Course, discover_courses, scan_course

ROOT = Path(__file__).resolve().parent
DOCS_DIR = ROOT / "docs"
HOME_TEMPLATE = ROOT / "assets" / "home.md"
OVERVIEW_MARKER = "<!-- COURSE_OVERVIEW -->"


def render_index(courses: list[Course]) -> str:
    """把课程总览注入首页模板，生成 docs/index.md。"""
    home = HOME_TEMPLATE.read_text(encoding="utf-8")
    if OVERVIEW_MARKER not in home:
        print(f"警告：assets/home.md 中未找到 {OVERVIEW_MARKER}，首页将不包含课程总览。")
        return home
    return home.replace(OVERVIEW_MARKER, render_home_overview(courses))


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
    scanned: list[Course] = []
    for name in courses:
        course = scan_course(ROOT / name, ROOT)
        scanned.append(course)
        out_path = DOCS_DIR / f"{name}.md"
        out_path.write_text(render_course_page(course), encoding="utf-8", newline="\n")
        print(f"  ✓ {name}（{course.file_count} 个文件）")

    index_path = DOCS_DIR / "index.md"
    index_path.write_text(render_index(scanned), encoding="utf-8", newline="\n")
    print("  ✓ 首页 index.md（含课程总览）")
    print("全部生成完成！")


if __name__ == "__main__":
    main()
