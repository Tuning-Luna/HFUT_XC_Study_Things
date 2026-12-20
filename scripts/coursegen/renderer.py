# encoding: utf-8
"""把课程文件树渲染为 MkDocs 页面内容（README Markdown + 文件浏览器组件）。"""
from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .nav import group_courses
from .scanner import Course

_TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"

_env = Environment(
    loader=FileSystemLoader(_TEMPLATE_DIR, encoding="utf-8"),
    autoescape=True,
    trim_blocks=True,
    lstrip_blocks=True,
    undefined=StrictUndefined,
)

# 扩展名 -> 徽标类别；新增类型只需在此登记
_KIND_BY_EXT = {
    "pdf": "pdf",
    "ppt": "ppt", "pptx": "ppt", "pps": "ppt", "ppsx": "ppt",
    "doc": "doc", "docx": "doc",
    "xls": "xls", "xlsx": "xls", "csv": "xls",
    "zip": "zip", "rar": "zip", "7z": "zip", "tar": "zip", "gz": "zip", "jar": "zip",
    "c": "code", "cc": "code", "cpp": "code", "cxx": "code", "h": "code", "hh": "code",
    "hpp": "code", "java": "code", "py": "code", "js": "code", "ts": "code", "vue": "code",
    "html": "code", "css": "code", "sql": "code", "s": "code", "asm": "code", "sh": "code",
    "json": "code", "xml": "code", "yml": "code", "yaml": "code", "ipynb": "code",
    "v": "code", "sv": "code",
    "png": "img", "jpg": "img", "jpeg": "img", "gif": "img", "webp": "img", "svg": "img",
    "bmp": "img", "ico": "img",
    "mp3": "audio", "wav": "audio", "flac": "audio", "m4a": "audio", "ogg": "audio",
    "mp4": "video", "avi": "video", "mkv": "video", "mov": "video", "webm": "video",
    "exe": "exe", "msi": "exe", "apk": "exe", "bat": "exe", "dll": "exe",
    "txt": "txt", "md": "txt",
}

_LABEL_BY_KIND = {
    "pdf": "PDF", "ppt": "PPT", "doc": "DOC", "xls": "XLS", "zip": "ZIP",
    "code": "CODE", "img": "IMG", "audio": "AUDIO", "video": "VIDEO",
    "exe": "EXE", "txt": "TXT",
}


def file_badge(filename: str) -> dict[str, str]:
    """根据扩展名返回徽标文案与样式类别；未知类型回退为扩展名或 FILE。"""
    suffix = Path(filename).suffix.lower().lstrip(".")
    kind = _KIND_BY_EXT.get(suffix, "other")
    if kind != "other":
        label = _LABEL_BY_KIND[kind]
    elif suffix and len(suffix) <= 4:
        label = suffix.upper()
    else:
        label = "FILE"
    return {"label": label, "kind": kind}


def human_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    value = float(size)
    for unit in ("KB", "MB", "GB", "TB"):
        value /= 1024
        if value < 1024 or unit == "TB":
            return f"{value:.0f} {unit}" if value >= 10 else f"{value:.1f} {unit}"
    return f"{size} B"


_env.filters["file_badge"] = file_badge
_env.filters["human_size"] = human_size


def render_course_page(course: Course) -> str:
    """生成 docs/<课程>.md 的完整内容。"""
    template = _env.get_template("course.html.j2")
    sections = []
    readme = course.readme_text.strip()
    if readme:
        sections.append(readme)
    sections.append(template.render(course=course).strip())
    return "\n\n".join(sections) + "\n"


def render_home_overview(courses: list[Course]) -> str:
    """生成首页的课程总览区块：整体统计 + 按学年分组的课程卡片。"""
    by_name = {course.name: course for course in courses}
    groups = [
        {
            "name": group_name,
            "courses": [
                {
                    "title": title,
                    "filename": f"{name}.md",
                    "file_count": by_name[name].file_count,
                    "total_size": by_name[name].total_size,
                }
                for title, name in entries
            ],
        }
        for group_name, entries in group_courses([course.name for course in courses])
    ]
    template = _env.get_template("home_overview.html.j2")
    return template.render(
        groups=groups,
        total_courses=len(courses),
        total_files=sum(course.file_count for course in courses),
        total_size=sum(course.total_size for course in courses),
    ).strip()
