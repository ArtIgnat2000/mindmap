"""Регрессия: задания, карточки, признаки, автосохранение.
Запуск: python3 tests/smoke2.py  (из корня workspace, файл mindmap-kids.html рядом)"""
from playwright.sync_api import sync_playwright
import os

APP = os.path.join(os.path.dirname(__file__), "..", "mindmap-kids.html")
errors = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1400,"height":900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto("file://" + os.path.abspath(APP))
    pg.wait_for_timeout(900)
    assert pg.is_visible("#modal"), "help modal not shown"
    pg.click("#modalOk"); pg.wait_for_timeout(200)

    pg.click("#btnTasks"); pg.wait_for_timeout(300)
    heads = pg.locator(".task-head").all_inner_texts()
    assert len(heads) == 2, f"section heads: {heads}"
    assert pg.locator(".task-card").count() == 9, f"cards: {pg.locator('.task-card').count()}"

    # Задание 1: nn-skeleton
    pg.locator(".task-card").first.click(); pg.wait_for_timeout(400)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(300)
    assert pg.locator(".node").count() == 1, "skeleton root only"
    assert pg.locator("#cardsTab").is_hidden(), "cards tab hidden for skeleton"
    zones = ["Вокруг Кремля","Большая Покровская","Старые улочки","Стрелка и Заречная часть","Зелёные места","Автозавод и Сормово"]
    for z in zones:
        pg.locator(".node.root").click(); pg.wait_for_timeout(120)
        pg.click('#toolbar button[data-act="add"]'); pg.wait_for_timeout(150)
        pg.fill("#modal input", z); pg.click("#modalOk"); pg.wait_for_timeout(180)
    assert pg.locator(".node").count() == 7, f"expected 7, got {pg.locator('.node').count()}"
    pg.wait_for_timeout(300)
    assert "Супер" in pg.locator("#toast").inner_text(), "goal toast missing"
    tb = pg.locator("#toolbar").bounding_box()
    assert tb and tb["x"] >= 0 and tb["x"] + tb["width"] <= 1400, f"toolbar offscreen: {tb}"

    # Задание 2: nn-fill + карточки
    pg.click("#btnTasks"); pg.wait_for_timeout(300)
    pg.locator(".task-card").nth(1).click(); pg.wait_for_timeout(400)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(300)
    assert pg.locator(".node").count() == 7, "fill starts with 6 zones"
    assert pg.locator("#cardsPanel.on").count() == 1, "cards auto-open"
    assert pg.locator(".ccard").count() == 27, "27 cards"
    assert pg.locator(".cgroup").count() == 6, "6 zone groups"
    pg.locator(".ccard").first.click(); pg.wait_for_timeout(300)
    assert pg.locator(".node").count() == 8, "sight added"
    pg.locator(".ccard").first.click(); pg.wait_for_timeout(300)
    assert "уже на карте" in pg.locator("#toast").inner_text(), "dup toast"
    assert pg.locator(".ccard.done").count() == 1, "done mark"
    assert "1/27" in pg.locator("#taskChipTitle").inner_text(), "chip progress"
    for i in [1, 8, 12, 16, 22]:
        pg.locator(".ccard").nth(i).click(); pg.wait_for_timeout(200)
    assert pg.locator(".ccard.done").count() == 6, "done marks"
    assert "6/27" in pg.locator("#taskChipTitle").inner_text()
    pg.click("#cardsClose"); pg.wait_for_timeout(300)
    assert pg.locator("#cardsTab").is_visible(), "tab reappears"
    pg.click("#cardsTab"); pg.wait_for_timeout(300)
    assert pg.locator("#cardsPanel.on").count() == 1, "tab reopens"

    # Задание 3: nn-signs
    pg.click("#btnTasks"); pg.wait_for_timeout(300)
    pg.locator(".task-card").nth(2).click(); pg.wait_for_timeout(400)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(300)
    assert pg.locator(".node").count() == 5, "root + 4 signs"
    pg.locator(".ccard").first.click(); pg.wait_for_timeout(250)
    assert "ветку-признак" in pg.locator("#toast").inner_text(), "sign toast"
    assert pg.locator(".node").count() == 5, "no node without sign"
    pg.locator('.node.d1', has_text="Красивое").click(); pg.wait_for_timeout(200)
    pg.locator(".ccard").first.click(); pg.wait_for_timeout(300)
    assert pg.locator(".node").count() == 6, "sign add"
    pg.locator(".ccard").nth(3).click(); pg.wait_for_timeout(300)
    assert pg.locator(".node").count() == 7, "consecutive sign add"
    assert pg.locator(".cgroup").count() == 0, "no groups in sign mode"

    # универсальное задание
    pg.click("#btnTasks"); pg.wait_for_timeout(300)
    pg.locator(".task-card").nth(3).click(); pg.wait_for_timeout(400)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(300)
    assert pg.locator(".node").count() == 1, "storm root"
    assert pg.locator("#cardsTab").is_hidden(), "tab hidden generic"
    pg.locator(".node.root").click(); pg.wait_for_timeout(150)
    pg.click('#toolbar button[data-act="add"]'); pg.wait_for_timeout(150)
    pg.fill("#modal input", "Идея"); pg.click("#modalOk"); pg.wait_for_timeout(250)
    assert pg.locator(".node").count() == 2, "generic add"

    # автосохранение
    pg.reload(); pg.wait_for_timeout(800)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(200)
    assert "Идея" in pg.content(), "persistence"
    assert pg.locator("#cardsTab").is_hidden()
    b.close()

print("CONSOLE ERRORS:", errors if errors else "none")
print("ALL TESTS PASSED")
