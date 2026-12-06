#!/usr/bin/env python3
"""Иконки приложения для iPad/телефона: «Добавить на экран Домой».

    python3 tools/make_icons.py

Рисует тот же знак, что и favicon сайта: чернильный квадрат, ветки карты
мыслей и золотые узлы. Файлы кладутся в assets/icons/.
"""
from __future__ import annotations

import math
import pathlib

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "icons"

INK = (32, 52, 75)
PAPER = (248, 245, 237)
GOLD = (170, 122, 49)

# знак в сетке 100×100 (как в favicon): центр и четыре ветки
CENTER = (50, 50)
LEAVES = [(31, 31), (69, 31), (70, 54), (34, 68)]


def draw(size: int, path: pathlib.Path) -> None:
    ss = 4  # сглаживание: рисуем крупнее и уменьшаем
    S = size * ss
    img = Image.new("RGB", (S, S), INK)
    d = ImageDraw.Draw(img)
    k = S / 100

    stroke = max(1, round(4.2 * k))
    for lx, ly in LEAVES:
        d.line([CENTER[0] * k, CENTER[1] * k, lx * k, ly * k], fill=PAPER, width=stroke)
    for cx, cy, r in [(CENTER[0], CENTER[1], 7.6)] + [(x, y, 5.4) for x, y in LEAVES]:
        rr = r * k
        d.ellipse([cx * k - rr, cy * k - rr, cx * k + rr, cy * k + rr],
                  fill=GOLD if (cx, cy) == CENTER else PAPER)

    img = img.resize((size, size), Image.LANCZOS)
    # скругление под iOS не нужно (система маскирует сама), но края чистим
    img.save(path)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for size, name in [(180, "apple-touch-icon.png"), (192, "icon-192.png"),
                       (512, "icon-512.png")]:
        draw(size, OUT / name)
        print("→", (OUT / name).relative_to(ROOT), size)


if __name__ == "__main__":
    main()
