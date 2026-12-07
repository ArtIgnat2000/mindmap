#!/usr/bin/env python3
"""Номер релиза проекта: файл VERSION — единственный источник правды.

    python3 tools/release.py --show     показать текущий номер
    python3 tools/release.py            подставить номер в шапку всех страниц
    python3 tools/release.py --bump     поднять номер на 1 и подставить
    python3 tools/release.py --check    проверить, что страницы не отстают (для CI)

Правило: номер поднимается перед каждым деплоем (то есть перед мержем в main).
CI не даст опубликовать сайт, если на страницах старый номер.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION_FILE = ROOT / "VERSION"
PAGES = [
    "index.html",
    "plan.html",
    "proekt.html",
    "mesta.html",
    "mindmap-kids.html",
    "print-12-spisok.html",
    "print-12-znachki.html",
    "print-raskraski.html",
]
PATTERN = re.compile(r'(<span class="release"[^>]*>)([^<]*)(</span>)')


def version() -> str:
    text = VERSION_FILE.read_text(encoding="utf-8").strip()
    return text or "1.0"


def current() -> str:
    return "v" + version()


def bump() -> str:
    parts = version().split(".")
    if len(parts) < 2:
        parts.append("0")
    # 1.19 -> 1.20, а 1.19.3 -> 1.19.4
    parts[-1] = str(int(parts[-1]) + 1) if len(parts) > 2 else str(int(parts[1]) + 1)
    new = ".".join(parts)
    VERSION_FILE.write_text(new + "\n", encoding="utf-8")
    return new


def stamp(pages: list[str] | None = None) -> int:
    value = current()
    touched = 0
    for name in pages or PAGES:
        path = ROOT / name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        new, count = PATTERN.subn(lambda m: m.group(1) + value + m.group(3), text)
        if count:
            path.write_text(new, encoding="utf-8")
            touched += count
    return touched


def stale() -> list[str]:
    value = current()
    bad = []
    for name in PAGES:
        path = ROOT / name
        if not path.exists():
            continue
        for found in PATTERN.findall(path.read_text(encoding="utf-8")):
            if found[1] != value:
                bad.append(f"{name}: {found[1]} вместо {value}")
    return bad


def main() -> int:
    args = sys.argv[1:]
    if "--show" in args:
        print(current())
        return 0
    if "--bump" in args:
        new = bump()
        stamp()
        print(f"релиз поднят до v{new}")
        return 0
    if "--check" in args:
        bad = stale()
        if bad:
            print("Номер релиза отстаёт:\n  " + "\n  ".join(bad), file=sys.stderr)
            print("Поднимите номер: python3 tools/release.py --bump", file=sys.stderr)
            return 1
        print(f"релиз {current()} — на всех страницах")
        return 0
    print(f"релиз {current()} → обновлено {stamp()} меток")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
