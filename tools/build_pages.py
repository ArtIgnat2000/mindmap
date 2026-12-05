#!/usr/bin/env python3
"""Собирает статические страницы сайта из markdown-исходников.

    python3 tools/build_pages.py

Читает:
    plan-zanyatiy-mentalkarty.md  ->  plan.html
    README.md                     ->  proekt.html

Требуется пакет markdown:  pip install markdown
"""
from __future__ import annotations

import html
import pathlib
import re

import markdown

from sitekit import page as site_page

ROOT = pathlib.Path(__file__).resolve().parent.parent

PAGES = [
    {
        "src": "plan-zanyatiy-mentalkarty.md",
        "out": "plan.html",
        "title": "План занятий на 4 раза",
        "lead": "Пошаговый план для взрослого: как за четыре встречи по 20–30 минут "
                "научить ребёнка 8 лет составлять ментальные карты.",
        "chips": ["4 занятия", "20–30 минут", "для родителя"],
        "chip_class": "amber",
        "other": ("proekt.html", "ℹ️ О проекте"),
    },
    {
        "src": "README.md",
        "out": "proekt.html",
        "title": "О проекте",
        "lead": "Как устроен сайт, откуда взялись данные о местах, как запустить его "
                "локально и что проверяют автотесты.",
        "chips": ["устройство", "данные", "тесты"],
        "chip_class": "green",
        "other": ("plan.html", "📘 План занятий"),
    },
]

TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "",
    "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}


def ru_slugify(value: str, separator: str = "-", *args, **kwargs) -> str:
    """Читаемые якоря для русских заголовков: «Занятие 1. Скелет» -> zanyatie-1-skelet."""
    text = "".join(TRANSLIT.get(ch, ch) for ch in value.lower())
    text = re.sub(r"[^a-z0-9]+", separator, text)
    return text.strip(separator) or "razdel"


MD_EXTENSIONS = ["extra", "sane_lists", "toc"]
MD_EXT_CONFIG = {"toc": {"permalink": False, "toc_depth": "2-2", "slugify": ru_slugify}}


def normalize_nested_lists(text: str) -> str:
    """В исходниках вложенные пункты сдвинуты на 3 пробела — markdown ждёт 4.

    Поднимаем отступ вложенных маркеров до 4, чтобы списки внутри пунктов
    превращались в настоящие <ul>.
    """
    out = []
    for line in text.split("\n"):
        m = re.match(r"^( +)([-*+])\s+", line)
        if m:
            indent = len(m.group(1))
            if 0 < indent < 8:
                indent = 4
            line = " " * indent + line.lstrip()
        out.append(line)
    return "\n".join(out)


def build_toc(tokens: list[dict]) -> str:
    items = [
        f'<li><a href="#{html.escape(t["id"])}">{t["html"]}</a></li>' for t in tokens
    ]
    if len(items) < 2:
        return ""
    return (
        '<nav class="toc" aria-label="На этой странице">'
        "<h4>На этой странице</h4><ul>"
        + "".join(items)
        + "</ul></nav>"
    )


def convert(source: str) -> tuple[str, str]:
    """Возвращает (html, оглавление) из markdown-текста без первого заголовка H1."""
    text = normalize_nested_lists(source.replace("\r\n", "\n"))
    # убираем первый H1: его роль играет заголовок страницы
    text = re.sub(r"\A\s*#\s+.*?\n", "", text, count=1)
    md = markdown.Markdown(extensions=MD_EXTENSIONS, extension_configs=MD_EXT_CONFIG)
    body = md.convert(text)
    # чек-листы «- [ ] ...» превращаем в настоящие (только для чтения) чекбоксы
    body = body.replace("<li>[ ] ", '<li><input type="checkbox" disabled> ')
    body = re.sub(r"<li>\[[xX]\] ", '<li><input type="checkbox" disabled checked> ', body)
    return body, build_toc(md.toc_tokens)


def build_page(cfg: dict) -> None:
    source = (ROOT / cfg["src"]).read_text(encoding="utf-8")
    body, toc = convert(source)
    chips = "".join(
        f'<span class="chip {cfg.get("chip_class", "")}">{html.escape(c)}</span>'
        for c in cfg["chips"]
    )
    other_href, other_label = cfg["other"]
    body_html = f"""  <div class="wrap article-wrap">
    <div class="article-head">
      <div class="breacrumps"><a href="index.html">Главная</a> → {html.escape(cfg["title"])}</div>
      <h1>{html.escape(cfg["title"])}</h1>
      <p class="lead">{html.escape(cfg["lead"])}</p>
      <div class="chips">{chips}</div>
    </div>

    <article class="article">
      {toc}
      {body}
    </article>

    <div class="end-nav">
      <a class="btn btn-primary" href="mindmap-kids.html">🗺️ Открыть приложение</a>
      <a class="btn btn-ghost" href="{other_href}">{other_label}</a>
      <a class="btn btn-ghost" href="index.html">← На главную</a>
    </div>
  </div>

  <div class="wrap">
    <div class="footer-note" style="margin:0 0 40px;border:0;padding:0">
      Исходный markdown этой страницы: <a href="{cfg["src"]}">{cfg["src"]}</a>.
    </div>
  </div>"""
    out = site_page(
        f'{html.escape(cfg["title"])} — Карта мыслей',
        html.escape(cfg["lead"]),
        body_html,
        active_href=cfg["out"],
    )
    (ROOT / cfg["out"]).write_text(out, encoding="utf-8")
    print(f'{cfg["src"]} -> {cfg["out"]} ({len(out) // 1024} kB)')


def main() -> None:
    for cfg in PAGES:
        build_page(cfg)


if __name__ == "__main__":
    main()
