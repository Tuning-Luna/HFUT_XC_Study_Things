# encoding: utf-8
"""MkDocs hooks：构建时根据课程目录自动生成导航。"""
from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from scripts.coursegen.nav import build_nav
from scripts.coursegen.scanner import discover_courses


def on_config(config):
    config["nav"] = build_nav(discover_courses(_ROOT))
    return config
