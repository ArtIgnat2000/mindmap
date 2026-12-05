"""Общие куски разметки для генерируемых страниц (шапка, подвал, ссылки)."""
from __future__ import annotations

NAV = [
    ("mindmap-kids.html", "Приложение"),
    ("mesta.html", "Места"),
    ("plan.html", "План занятий"),
    ("index.html#features", "Возможности"),
    ("proekt.html", "О проекте"),
]

HEADER = """<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="index.html">
      <span class="logo">🗺️</span>
      <span>Карта мыслей<small>ментальные карты для детей</small></span>
    </a>
    <nav class="nav">
{links}
    </nav>
    <a class="btn btn-primary btn-sm" href="mindmap-kids.html">Открыть приложение →</a>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <h4>Приложение</h4>
        <a href="mindmap-kids.html">Открыть карту мыслей</a>
        <a href="mesta.html">27 мест Нижнего Новгорода</a>
        <a href="plan.html">План занятий на 4 раза</a>
        <a href="proekt.html">О проекте и файлах</a>
      </div>
      <div>
        <h4>Материалы</h4>
        <a href="https://artignat2000.github.io/AttractionsNN/" target="_blank" rel="noopener">Презентация «Нижний Новгород»</a>
        <a href="data/nn-data.js" download>Данные о 27 местах (js)</a>
        <a href="plan-zanyatiy-mentalkarty.md" download>План занятий (markdown)</a>
      </div>
      <div>
        <h4>Проект</h4>
        <a href="https://github.com/ArtIgnat2000/AttractionsNN" target="_blank" rel="noopener">AttractionsNN на GitHub</a>
        <a href="https://github.com/ArtIgnat2000/mindmap" target="_blank" rel="noopener">Репозиторий сайта</a>
        <a href="HANDOFF.md" download>HANDOFF.md для разработчика</a>
      </div>
    </div>
    <div class="footer-note">
      «Карта мыслей» — учебный проект для школьного задания по окружающему миру.
      Данные о достопримечательностях — из проекта AttractionsNN. Карты хранятся в браузере (localStorage) и не покидают устройство.
    </div>
  </div>
</footer>"""

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E"
           "%3Ctext y='.9em' font-size='90'%3E%F0%9F%97%BA%EF%B8%8F%3C/text%3E%3C/svg%3E")


def header(active_href: str | None = None) -> str:
    links = []
    for href, title in NAV:
        cls = ' class="is-active"' if href == active_href else ""
        links.append(f'      <a href="{href}"{cls}>{title}</a>')
    return HEADER.format(links="\n".join(links))


def page(title: str, description: str, body: str, active_href: str | None = None) -> str:
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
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

{FOOTER}

</body>
</html>
"""
