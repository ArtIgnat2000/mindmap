#!/usr/bin/env python3
"""Собирает страницу-каталог «27 мест» из данных проекта AttractionsNN.

    python3 tools/build_places.py

Читает data/nn-data.js (объект siteData) и пишет mesta.html.
Скрипт не требует сторонних пакетов.
"""
from __future__ import annotations

import html
import json
import pathlib

from sitekit import page as site_page

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "nn-data.js"
OUT = ROOT / "mesta.html"

def load_data() -> dict:
    source = DATA.read_text(encoding="utf-8")
    payload = source[source.index("{"): source.rindex("}") + 1]
    return json.loads(payload)


def place_card(sight: dict) -> str:
    color = sight.get("color", "#3b82f6")
    soft = sight.get("colorSoft", "#eff6ff")
    stamp = sight.get("stamp") or ""
    star = (
        '<span class="place-star" title="Главное место проекта">★ главное</span>'
        if sight.get("key")
        else ""
    )
    stamp_html = (
        f'<span class="place-stamp" style="background:{soft};color:{color}">{html.escape(stamp)}</span>'
        if stamp else ""
    )
    return f"""      <article class="place" style="--place:{color};--place-soft:{soft}">
        <div class="place-top">{stamp_html}{star}</div>
        <h3>{html.escape(sight["name"])}</h3>
        <p class="place-kind">{html.escape(sight.get("kind", ""))}</p>
        <p class="place-hook">{html.escape(sight.get("hook", ""))}</p>
        <p class="place-wow"><span class="wow-tag">вау-факт</span>{html.escape(sight.get("wow", ""))}</p>
      </article>"""


def zone_section(zone: str, sights: list[dict], total: int) -> str:
    cards = "\n".join(place_card(s) for s in sights)
    n = len(sights)
    word = "место" if n % 10 == 1 and n % 100 != 11 else ("места" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "мест")
    stage = sights[0]["_stage"]
    return f"""    <section class="zone" id="{anchor(zone)}">
      <div class="zone-head">
        <h2><span class="zone-num">{stage:02d}</span>{html.escape(zone)}</h2>
        <span class="zone-count">{n} {word}</span>
      </div>
      <div class="places-grid">
{cards}
      </div>
    </section>"""


def anchor(value: str) -> str:
    table = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
        "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
        "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
        "ф": "f", "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "",
        "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    }
    text = "".join(table.get(ch, ch) for ch in value.lower())
    return "".join(ch if ch.isalnum() else "-" for ch in text).strip("-").replace("--", "-")


def build() -> None:
    data = load_data()
    signs = data["signs"]
    sightings = data["sights"]

    zones: list[str] = []
    for sight in sightings:
        if sight["zone"] not in zones:
            zones.append(sight["zone"])
    for i, zone in enumerate(zones, start=1):
        for sight in sightings:
            if sight["zone"] == zone:
                sight["_stage"] = i

    key_count = sum(1 for s in sightings if s.get("key"))
    sections = "\n".join(
        zone_section(zone, [s for s in sightings if s["zone"] == zone], len(sightings))
        for zone in zones
    )
    sign_chips = "".join(
        f'<li><span class="sign" style="background:{s["colorSoft"]};color:{s["color"]}">'
        f'{html.escape(s["title"])}</span>{html.escape(s["text"])}</li>'
        for s in signs
    )
    nav_links = "".join(
        f'<a href="#{anchor(zone)}">{html.escape(zone)}</a>' for zone in zones
    )

    body = f"""  <div class="wrap">
    <div class="article-head">
      <div class="breacrumps"><a href="index.html">Главная</a> → Места</div>
      <h1>27 мест Нижнего Новгорода</h1>
      <p class="lead">
        Это те самые данные, из которых собираются карточки в приложении:
        шесть маршрутов, {len(sightings)} достопримечательностей, {key_count} главных мест
        и один «вау-факт» на каждое. Можно читать перед занятием или проверять себя после.
      </p>
      <div class="chips">
        <span class="chip">{len(sightings)} мест</span>
        <span class="chip">{len(zones)} маршрутов</span>
        <span class="chip amber">{key_count} главных</span>
        <span class="chip green">{len(signs)} признака</span>
      </div>
    </div>

    <div class="zone-nav">{nav_links}</div>

    <div class="signs-box">
      <h2>Четыре признака места</h2>
      <p>В задании «🌟 Признаки мест» ребёнок раскладывает места не по географии, а по смыслу —
         вот по этим четырём признакам из проекта.</p>
      <ul class="signs-list">{sign_chips}</ul>
    </div>

{sections}

    <div class="print-cta">
      <div>
        <h2>Две печатные формы A4</h2>
        <p>Крупный список — чтобы читать с листа. Лист со значками — чтобы показать у доски.
           Без мелких деталей: печатается на обычном принтере.</p>
      </div>
      <div class="print-cta-actions">
        <a class="btn btn-quiet" href="print-12-spisok.html">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h10"/></svg>
          Список
        </a>
        <a class="btn btn-quiet" href="print-12-znachki.html">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/></svg>
          Значки
        </a>
      </div>
    </div>

    <div class="places-cta">
      <div>
        <h2>Разложить эти места по веткам</h2>
        <p>В приложении каждая карточка с фактом встаёт в свой маршрут одним нажатием.</p>
      </div>
      <a class="btn btn-primary" href="mindmap-kids.html">Открыть приложение</a>
    </div>
  </div>"""

    out = site_page(
        "27 мест Нижнего Новгорода — Карта мыслей",
        f"Каталог из {len(sightings)} достопримечательностей Нижнего Новгорода по шести "
        "маршрутам: краткое описание и интересный факт о каждом месте.",
        body,
        active_href="mesta.html",
    )
    OUT.write_text(out, encoding="utf-8")
    print(f"data/nn-data.js -> mesta.html ({len(out) // 1024} kB, {len(sightings)} мест)")


if __name__ == "__main__":
    build()
