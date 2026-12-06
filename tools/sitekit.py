"""Общие куски разметки для генерируемых страниц (шапка, подвал, обёртка).

Разметка соответствует новому дизайну — см. docs/design.md.
"""
from __future__ import annotations

import pathlib

try:
    from release import current as release_current
except Exception:  # запуск не из tools/
    def release_current() -> str:
        return "v" + (pathlib.Path(__file__).resolve().parent.parent / "VERSION").read_text().strip()

NAV = [
    ("mindmap-kids.html", "Приложение"),
    ("mesta.html", "Места"),
    ("plan.html", "План занятий"),
    ("proekt.html", "О проекте"),
]

MARK = """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">
          <path d="M12 12 9 9M12 12l3-3M12 12l3.2.7M12 12 8.8 15"/>
          <circle cx="12" cy="12" r="1.9" fill="currentColor" stroke="none"/>
          <circle cx="8.4" cy="8.4" r="1.5"/><circle cx="15.6" cy="8.4" r="1.5"/>
          <circle cx="15.8" cy="13.4" r="1.5"/><circle cx="8.2" cy="15.6" r="1.5"/>
        </svg>"""

HEADER = """<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="index.html">
      <i class="mark" aria-hidden="true"></i>
      <span>Карта мыслей</span>
    </a>
    <nav class="nav">
{links}
    </nav>
    <span class="release" id="release">{release}</span>
    <a class="header-cta" href="mindmap-kids.html">Открыть</a>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="index.html">
          <i class="mark" aria-hidden="true"></i>
          <span>Карта мыслей</span>
        </a>
        <p>Ментальные карты для детей 8–10 лет. Учебный проект по окружающему миру.</p>
      </div>
      <div>
        <h4>Игра</h4>
        <a href="mindmap-kids.html">Открыть карту мыслей</a>
        <a href="mesta.html">27 мест</a>
        <a href="plan.html">План занятий</a>
      </div>
      <div>
        <h4>Материалы</h4>
        <a href="https://artignat2000.github.io/AttractionsNN/" target="_blank" rel="noopener">Презентация проекта</a>
        <a href="data/nn-data.js" download>Данные о местах</a>
        <a href="plan-zanyatiy-mentalkarty.md" download>План занятий (md)</a>
      </div>
      <div>
        <h4>Проект</h4>
        <a href="proekt.html">О проекте</a>
        <a href="docs/design.md">Дизайн и исследования</a>
        <a href="https://github.com/ArtIgnat2000/mindmap" target="_blank" rel="noopener">Репозиторий</a>
      </div>
    </div>
    <div class="footer-note">
      <span>Данные — AttractionsNN</span>
      <span>Карты хранятся в браузере и не покидают устройство</span>
    </div>
  </div>
</footer>"""

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E"
           "%3Crect width='100' height='100' rx='24' fill='%23141413'/%3E"
           "%3Cg fill='none' stroke='%23fff' stroke-width='4' stroke-linecap='round'%3E"
           "%3Cpath d='M50 50 31 31M50 50l19-19M50 50l20 4M50 50 34 68'/%3E%3C/g%3E"
           "%3Cg fill='%23fff'%3E%3Ccircle cx='50' cy='50' r='7'/%3E%3Ccircle cx='31' cy='31' r='5'/%3E"
           "%3Ccircle cx='69' cy='31' r='5'/%3E%3Ccircle cx='70' cy='54' r='5'/%3E%3Ccircle cx='34' cy='68' r='5'/%3E%3C/g%3E"
           "%3C/svg%3E")


def header(active_href: str | None = None) -> str:
    links = []
    for href, title in NAV:
        cls = ' class="is-active"' if href == active_href else ""
        links.append(f'      <a href="{href}"{cls}>{title}</a>')
    return HEADER.format(links="\n".join(links), mark=MARK, release=release_current())


def page(title: str, description: str, body: str, active_href: str | None = None) -> str:
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#f8f5ed">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Карта мыслей">
<link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="assets/site.css">
</head>
<body>

{header(active_href)}

<main>
{body}
</main>

FOOTER

</body>
</html>
"""
