#!/usr/bin/env python3
"""Две печатные формы A4 по 12 главным местам.

    python3 tools/build_print.py

1. print-12-spisok.html  — крупный список, хорошо видимые строки, галочки.
2. print-12-znachki.html — 12 рисунков мест (те же, что в карточках и в мастере) + подписи.
3. print-raskraski.html — 27 контурных рисунков-раскрасок: печатать и наклеивать на карту.

Данные берутся из data/nn-data.js (места с key: true), рисунки — из набора ART
в mindmap-kids.html: один источник правды, печать и приложение не расходятся.
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import release  # noqa: E402  — номер релиза из VERSION
DATA = ROOT / "data" / "nn-data.js"
ICONS = ROOT / "assets" / "icons"

APP = ROOT / "mindmap-kids.html"

# набор рисунков мест живёт в приложении: строка вида  'kremlin':'<svg viewBox="0 0 40 40" ...></svg>'
ART_RE = re.compile(r"  '([a-z0-9-]+)':'(<svg viewBox=\"0 0 40 40\".*?</svg>)'", re.S)


def sight_art() -> dict[str, str]:
    """Словарь рисунков из приложения — чтобы печать и карта не расходились."""
    found = dict(ART_RE.findall(APP.read_text(encoding="utf-8")))
    if len(found) < 27:
        raise SystemExit(f"в {APP.name} найдено {len(found)} рисунков вместо 27")
    return found


def art_svg(art: dict[str, str], key: str) -> str:
    if key not in art:
        raise SystemExit(f"нет рисунка для места «{key}»")
    return art[key].strip()


BASE_CSS = """
  @font-face{
    font-family:"Unbounded";font-style:normal;font-weight:200 900;font-display:swap;
    src:url("assets/fonts/unbounded-cyrillic.woff2") format("woff2");
    unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;
  }
  @font-face{
    font-family:"Unbounded";font-style:normal;font-weight:200 900;font-display:swap;
    src:url("assets/fonts/unbounded-latin.woff2") format("woff2");
    unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD;
  }
  @font-face{
    font-family:"Manrope";font-style:normal;font-weight:200 800;font-display:swap;
    src:url("assets/fonts/manrope-cyrillic.woff2") format("woff2");
    unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;
  }
  @font-face{
    font-family:"Manrope";font-style:normal;font-weight:200 800;font-display:swap;
    src:url("assets/fonts/manrope-latin.woff2") format("woff2");
    unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD;
  }
  @font-face{
    font-family:"JetBrains Mono";font-style:normal;font-weight:100 800;font-display:swap;
    src:url("assets/fonts/mono-cyrillic.woff2") format("woff2");
    unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;
  }
  @font-face{
    font-family:"JetBrains Mono";font-style:normal;font-weight:100 800;font-display:swap;
    src:url("assets/fonts/mono-latin.woff2") format("woff2");
    unicode-range:U+0000-00FF,U+2026;
  }

  :root{
    --ink:#20344b;
    --muted:#536577;
    --gold:#805e28;
    --line:#20344b;
    --font:"Manrope","Segoe UI",sans-serif;
    --display:"Unbounded","Manrope",sans-serif;
    --mono:"JetBrains Mono",monospace;
  }
  *{box-sizing:border-box}
  html,body{margin:0;background:#e7e3d8;color:var(--ink);font-family:var(--font)}

  .toolbar{
    position:fixed;top:14px;right:14px;z-index:10;display:flex;gap:8px;align-items:center;
  }
  .toolbar a,.toolbar button{
    font:700 14px var(--font);padding:10px 18px;border-radius:999px;
    border:1px solid var(--ink);background:#fffefa;color:var(--ink);cursor:pointer;text-decoration:none;
  }
  .toolbar button{background:var(--ink);color:#fffefa}

  @page{size:A4 portrait;margin:0}

  .page{
    width:210mm;min-height:297mm;padding:14mm 16mm 10mm;margin:10mm auto;background:#fff;
    box-shadow:0 3px 14px rgba(32,52,75,.22);
    display:flex;flex-direction:column;position:relative;
    -webkit-print-color-adjust:exact;print-color-adjust:exact;
  }
  .eyebrow{
    margin:0 0 3mm;font:700 8.5pt var(--mono);letter-spacing:.14em;
    text-transform:uppercase;color:var(--gold);
  }
  h1{margin:0;font-family:var(--display);font-weight:700;font-size:27pt;line-height:1.04;letter-spacing:-.035em}
  .lead{margin:3.5mm 0 0;font:600 11pt/1.4 var(--font);color:var(--muted);max-width:120mm}
  .foot{
    margin-top:auto;padding-top:5mm;display:flex;justify-content:space-between;gap:10mm;
    font:700 7.5pt var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);
  }
  .foot .release{
    display:inline-block;padding:1mm 2.4mm;border:1px solid var(--line);border-radius:999px;
    letter-spacing:.04em;color:var(--ink);
  }

  @media print{
    html,body{background:#fff}
    .toolbar{display:none}
    .page{width:auto;min-height:auto;margin:0;box-shadow:none;break-after:page}
    .page:last-child{break-after:auto}
  }
"""

LIST_CSS = """
  .rows{list-style:none;margin:8mm 0 0;padding:0;flex:1;display:flex;flex-direction:column;justify-content:space-between}
  .rows li{
    display:grid;grid-template-columns:3mm 11mm 1fr 8mm;align-items:center;gap:6mm;
    padding:2.9mm 0;border-bottom:1.4pt solid rgba(32,52,75,.6);
  }
  .rows li:first-child{border-top:1.4pt solid rgba(32,52,75,.6)}
  .bar{width:3mm;height:10.5mm;border-radius:1.4mm;background:var(--c);-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .num{font:700 13pt var(--mono);color:var(--gold);font-variant-numeric:tabular-nums}
  .name{font-family:var(--display);font-weight:700;font-size:17pt;line-height:1.12;letter-spacing:-.03em}
  .box{width:7mm;height:7mm;border:1.4pt solid var(--ink);border-radius:1.4mm}
"""

MARKS_CSS = """
  .marks{
    flex:1;margin:7mm 0 0;display:grid;grid-template-columns:repeat(3,1fr);
    grid-auto-rows:1fr;gap:6mm 8mm;align-content:space-between;
  }
  .marks figure{margin:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2.5mm;text-align:center}
  .mark{
    width:38mm;height:38mm;padding:6mm;border-radius:50%;
    background:var(--soft);color:var(--c);
    -webkit-print-color-adjust:exact;print-color-adjust:exact;
  }
  .mark{display:flex;align-items:center;justify-content:center}
  .mark svg{width:100%;height:100%;display:block;stroke-width:1.55}
  .mark .ac{fill:currentColor;stroke:none}
  .marks figcaption{
    font-family:var(--display);font-weight:700;font-size:10pt;line-height:1.18;
    letter-spacing:-.02em;max-width:52mm;
  }
  .marks .zone{
    font:700 7.5pt var(--mono);letter-spacing:.06em;text-transform:uppercase;
    color:var(--gold);margin-top:.5mm;
  }
"""


COLORING_CSS = """
  .cut{
    flex:1;margin:6mm 0 0;display:grid;grid-template-columns:repeat(3,1fr);
    gap:5mm 6mm;align-content:start;
  }
  .tile{
    border:1.1pt dashed rgba(32,52,75,.65);border-radius:3mm;
    padding:3.5mm 3mm 3mm;display:flex;flex-direction:column;align-items:center;gap:2mm;
    break-inside:avoid;
  }
  .tile svg{width:46mm;height:46mm;display:block;stroke-width:1.9}
  .tile .cap{
    font-family:var(--display);font-weight:700;font-size:9pt;line-height:1.12;
    text-align:center;letter-spacing:-.02em;max-width:50mm;
  }
  .tile .num{font:700 7.5pt var(--mono);letter-spacing:.08em;color:var(--muted)}
  .hint{margin:4mm 0 0;font:600 9.5pt/1.4 var(--font);color:var(--muted)}
"""

# раскраска = тот же рисунок без заливок: только контур, чтобы раскрашивать карандашом
FILL_TINT = ' fill="currentColor" fill-opacity=".14"'
NO_STROKE = ' stroke="none"'
ACCENT = 'class="ac"'


def outline_svg(svg: str) -> str:
    """Убирает заливки и мягкую подложку — остаётся контур для раскрашивания."""
    out = svg.strip().replace(ACCENT, "").replace(FILL_TINT, "").replace(NO_STROKE, "")
    return out.replace("currentColor", "#2f2f2f")


def pack(items: list[dict], size: int) -> list[list[dict]]:
    return [items[i:i + size] for i in range(0, len(items), size)]


def build_coloring(items: list[dict]) -> str:
    art = sight_art()
    per_page = 9
    total = len(items)
    pages = []
    for page_no, chunk in enumerate(pack(list(enumerate(items, 1)), per_page), 1):
        cells = []
        for i, s in chunk:
            cells.append(f"""    <div class="tile">
      <span class="num">{i:02d} / {total}</span>
      {outline_svg(art[s["image"]])}
      <span class="cap">{html.escape(s["name"])}</span>
    </div>""")
        pages.append(f"""<div class="page">
  <header>
    <p class="eyebrow">Карта мыслей · Нижний Новгород · лист {page_no}</p>
    <h1>Раскраски: {total} мест</h1>
    <p class="lead">Раскрась карандашами, вырежь по пунктиру и наклей на свою карту —
      рядом с подписью места.</p>
  </header>

  <div class="cut">
{chr(10).join(cells)}
  </div>

  <footer class="foot">
    <span>Проект AttractionsNN · НААШ 186</span>
    <span>Карта мыслей · релиз <span class="release">{release.current()}</span></span>
  </footer>
</div>""")
    body = "\n\n".join(pages)
    return page(f"Печать: раскраски — {total} мест", COLORING_CSS, body)


def sights() -> list[dict]:
    raw = DATA.read_text(encoding="utf-8")
    data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    return [s for s in data["sights"] if s.get("key")]


def icon_svg(name: str) -> str:
    raw = (ICONS / name).read_text(encoding="utf-8")
    raw = raw.replace('width="24"', 'width="100%"').replace('height="24"', 'height="100%"')
    raw = raw.replace('stroke-width="1.9"', 'stroke-width="1.55"')
    return raw.strip()


def page(title: str, extra_css: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#f8f5ed">
<title>{title}</title>
<style>{BASE_CSS}{extra_css}</style>
</head>
<body>

<div class="toolbar">
  <a href="mesta.html">← К каталогу</a>
  <button type="button" onclick="window.print()">Печать A4</button>
</div>

{body}

</body>
</html>
"""


def build_list(items: list[dict]) -> str:
    rows = []
    for i, s in enumerate(items, 1):
        rows.append(
            f'    <li style="--c:{s["color"]}">'
            f'<span class="bar"></span>'
            f'<span class="num">{i:02d}</span>'
            f'<span class="name">{html.escape(s["name"])}</span>'
            f'<span class="box"></span>'
            f'</li>'
        )
    body = f"""<div class="page">
  <header>
    <p class="eyebrow">Карта мыслей · Нижний Новгород</p>
    <h1>{len(items)} главных мест</h1>
    <p class="lead">Список для занятия: прочитай название и отметь, где уже был.</p>
  </header>

  <ol class="rows">
{chr(10).join(rows)}
  </ol>

  <footer class="foot">
    <span>Проект AttractionsNN · НААШ 186</span>
    <span>Карта мыслей · релиз <span class="release">{release.current()}</span></span>
  </footer>
</div>"""
    return page(f"Печать: {len(items)} главных мест — список", LIST_CSS, body)


def build_marks(items: list[dict]) -> str:
    art = sight_art()
    cells = []
    for s in items:
        cells.append(f"""    <figure style="--c:{s["color"]};--soft:{s["colorSoft"]}">
      <div class="mark">{art_svg(art, s["image"])}</div>
      <figcaption>{html.escape(s["name"])}</figcaption>
      <span class="zone">{html.escape(s["zone"])}</span>
    </figure>""")
    body = f"""<div class="page">
  <header>
    <p class="eyebrow">Карта мыслей · Нижний Новгород</p>
    <h1>{len(items)} главных мест</h1>
    <p class="lead">Те же рисунки, что в карточках мест и в мастере: один рисунок — одно место.</p>
  </header>

  <div class="marks">
{chr(10).join(cells)}
  </div>

  <footer class="foot">
    <span>Проект AttractionsNN · НААШ 186</span>
    <span>Карта мыслей · релиз <span class="release">{release.current()}</span></span>
  </footer>
</div>"""
    return page(f"Печать: {len(items)} главных мест — рисунки", MARKS_CSS, body)


def all_sights() -> list[dict]:
    raw = DATA.read_text(encoding="utf-8")
    data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    return data["sights"]


def main() -> None:
    items = sights()
    (ROOT / "print-12-spisok.html").write_text(build_list(items), encoding="utf-8")
    (ROOT / "print-12-znachki.html").write_text(build_marks(items), encoding="utf-8")
    coloring = all_sights()
    (ROOT / "print-raskraski.html").write_text(build_coloring(coloring), encoding="utf-8")
    print(f"print-12-spisok.html и print-12-znachki.html — по {len(items)} мест; "
          f"print-raskraski.html — {len(coloring)} раскрасок")


if __name__ == "__main__":
    main()
