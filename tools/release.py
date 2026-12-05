#!/usr/bin/env python3
"""Номер релиза: считается по числу коммитов и штампуется в шапку страниц.

    python3 tools/release.py          # обновить номер во всех страницах
    python3 tools/release.py --show   # только показать текущий

Номер растёт сам при каждом коммите (и значит при каждом деплое),
поэтому вручную его увеличивать не нужно.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ["index.html", "plan.html", "proekt.html", "mesta.html", "mindmap-kids.html"]
PATTERN = re.compile(r'(<span class="release"[^>]*>)([^<]*)(</span>)')


def commits() -> int:
    try:
        out = subprocess.check_output(
            ["git", "rev-list", "--count", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        )
        return int(out.strip())
    except Exception:
        return 0


def current() -> str:
    n = commits()
    return f"v1.{n}" if n else "v1.0"


def stamp(files: list[str] | None = None) -> tuple[str, int]:
    version = current()
    touched = 0
    for name in files or FILES:
        path = ROOT / name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        new, count = PATTERN.subn(lambda m: m.group(1) + version + m.group(3), text)
        if count:
            path.write_text(new, encoding="utf-8")
            touched += count
    return version, touched


if __name__ == "__main__":
    if "--show" in sys.argv:
        print(current())
    else:
        version, touched = stamp()
        print(f"релиз {version} → обновлено {touched} меток")
