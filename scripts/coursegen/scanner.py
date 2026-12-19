# encoding: utf-8
"""扫描课程目录，产出结构化的课程文件树（不涉及任何展示细节）。"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

RAW_URL_PREFIX = "https://github.com/Tuning-Luna/HFUT_XC_Study_Things/raw/main"

# 仅在课程根目录识别为 README 的文件名
README_NAMES = {"README.md", "readme.md", "index.md", "README.MD"}

# 非课程内容的目录（隐藏目录统一由 is_included_dir 排除）
EXCLUDE_DIRS = {"docs", "site", "assets", "scripts", "test-gh-pages"}

_NATURAL_SPLIT = re.compile(r"(\d+)")


def natural_key(text: str) -> list:
    """自然排序键：让「第2章」排在「第10章」之前。"""
    return [int(part) if part.isdigit() else part.casefold() for part in _NATURAL_SPLIT.split(text)]


def is_included_dir(name: str) -> bool:
    return not name.startswith(".") and name not in EXCLUDE_DIRS


@dataclass(frozen=True)
class FileEntry:
    name: str
    rel_path: str  # 相对仓库根目录的 POSIX 路径
    url: str
    size: int


@dataclass
class DirNode:
    name: str
    files: list[FileEntry] = field(default_factory=list)
    dirs: list["DirNode"] = field(default_factory=list)
    file_count: int = 0
    total_size: int = 0


@dataclass
class Course:
    name: str
    files: list[FileEntry] = field(default_factory=list)
    dirs: list[DirNode] = field(default_factory=list)
    readme_text: str = ""
    file_count: int = 0
    dir_count: int = 0
    total_size: int = 0


def discover_courses(root: Path) -> list[str]:
    """返回仓库根目录下的课程目录名（已排除隐藏目录与非课程目录）。"""
    return sorted(
        entry.name
        for entry in root.iterdir()
        if entry.is_dir() and is_included_dir(entry.name)
    )


def _make_file(root: Path, path: Path) -> FileEntry:
    rel_path = path.relative_to(root).as_posix()
    return FileEntry(
        name=path.name,
        rel_path=rel_path,
        url=f"{RAW_URL_PREFIX}/{quote(rel_path, safe='/')}",
        size=path.stat().st_size,
    )


def _count_dirs(node: DirNode) -> int:
    return 1 + sum(_count_dirs(child) for child in node.dirs)


def _scan_dir(root: Path, directory: Path) -> DirNode:
    node = DirNode(name=directory.name)
    for entry in sorted(directory.iterdir(), key=lambda p: natural_key(p.name)):
        if entry.is_dir():
            if is_included_dir(entry.name):
                node.dirs.append(_scan_dir(root, entry))
        elif entry.is_file():
            node.files.append(_make_file(root, entry))
    node.file_count = len(node.files) + sum(child.file_count for child in node.dirs)
    node.total_size = sum(f.size for f in node.files) + sum(child.total_size for child in node.dirs)
    return node


def scan_course(course_dir: Path, root: Path) -> Course:
    course = Course(name=course_dir.name)
    readme_found = False

    for entry in sorted(course_dir.iterdir(), key=lambda p: natural_key(p.name)):
        if entry.is_dir():
            if is_included_dir(entry.name):
                course.dirs.append(_scan_dir(root, entry))
        elif entry.is_file():
            if entry.name in README_NAMES and not readme_found:
                course.readme_text = entry.read_text(encoding="utf-8")
                readme_found = True
            else:
                course.files.append(_make_file(root, entry))

    course.file_count = len(course.files) + sum(d.file_count for d in course.dirs)
    course.total_size = sum(f.size for f in course.files) + sum(d.total_size for d in course.dirs)
    course.dir_count = sum(_count_dirs(d) for d in course.dirs)
    return course
