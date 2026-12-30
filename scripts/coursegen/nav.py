# encoding: utf-8
"""根据课程目录自动生成 MkDocs 导航，避免新增课程时漏改 mkdocs.yml。"""
from __future__ import annotations

import re

from .scanner import natural_key

# 分组展示顺序；未列出的分组按名称自然排序追加在后面
GROUP_ORDER = ("公共课", "大一", "大二", "大三", "大四")

# 已有课程的展示顺序；未列出的新课程会自动追加到对应分组末尾
PREFERRED_TITLES = (
    "思政教材", "英语", "题库及答案",
    "高等数学", "线性代数", "数据结构", "Java", "电路与电子技术基础", "大学物理", "程序设计基础",
    "Python", "程序设计艺术", "机器人技术", "离散数学", "数字逻辑", "计算方法",
    "概率论与数理统计", "汇编", "大学物理实验", "嵌入式系统原理", "EDA实训学习",
    "编译原理", "机器学习", "计算机组成原理", "科研训练",
    "人工智能经济学", "计算机体系结构", "网络与信息安全技术", "人工智能原理", "数字媒体技术",
    "计算机图形学", "软件测试", "软件工程", "硬件综合设计", "操作系统", "计算机网络",
    "计算机应用项目实训课", "数据库系统",
    "现代企业管理",
)

_PREFERRED_INDEX = {title: index for index, title in enumerate(PREFERRED_TITLES)}
_COURSE_RE = re.compile(r"^【([^】]+)】(.*)$")


def parse_course(name: str) -> tuple[str, str]:
    """把「【大一】高等数学」拆成（分组, 展示名），不匹配时归入「其他」。"""
    match = _COURSE_RE.match(name)
    if match and match.group(2):
        return match.group(1), match.group(2)
    return "其他", name


def group_courses(courses: list[str]) -> list[tuple[str, list[tuple[str, str]]]]:
    """按分组与偏好顺序整理课程，返回 [(分组名, [(展示名, 目录名), ...]), ...]。"""
    groups: dict[str, list[tuple[str, str]]] = {}
    for name in courses:
        group, title = parse_course(name)
        groups.setdefault(group, []).append((title, name))

    ordered_groups = [group for group in GROUP_ORDER if group in groups]
    ordered_groups += sorted((group for group in groups if group not in GROUP_ORDER), key=natural_key)

    result: list[tuple[str, list[tuple[str, str]]]] = []
    for group in ordered_groups:
        entries = sorted(
            groups[group],
            key=lambda item: (
                _PREFERRED_INDEX.get(item[0], len(_PREFERRED_INDEX)),
                natural_key(item[0]),
            ),
        )
        result.append((group, entries))
    return result


def build_nav(courses: list[str]) -> list:
    """由课程目录名列表生成 MkDocs nav 结构。"""
    nav: list = [{"首页": "index.md"}, {"资料总览": "catalog.md"}]
    for group, entries in group_courses(courses):
        nav.append({group: [{title: f"{name}.md"} for title, name in entries]})
    return nav
