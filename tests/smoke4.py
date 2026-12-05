"""Файлы: перенос карт на другой компьютер.
Экспорт одной карты и архива всех карт, импорт архива, понятные подписи.
Запуск: python3 tests/smoke4.py
"""
from playwright.sync_api import sync_playwright
import json, os, re

APP = os.path.join(os.path.dirname(__file__), "..", "mindmap-kids.html")
errors = []

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1400, "height": 900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto("file://" + os.path.abspath(APP))
    pg.wait_for_timeout(900)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(200)

    # ---------- 1. подписи кнопок в панели «Мои карты» ----------
    pg.click("#btnLib"); pg.wait_for_timeout(250)
    labels = [t.strip() for t in pg.locator(".lib-actions .btn").all_inner_texts()]
    print("кнопки:", labels)
    assert any("Эта карта" in t for t in labels), "нет кнопки «Эта карта»"
    assert any("Все карты" in t for t in labels), "нет кнопки «Все карты файлом»"
    assert pg.locator(".lib-hint").count() == 1, "нет подсказки про перенос"

    # ---------- 2. две карты в библиотеке ----------
    pg.click("#libSave"); pg.wait_for_timeout(200)
    pg.fill("#modal input", "Карта один"); pg.click("#modalOk"); pg.wait_for_timeout(250)
    pg.evaluate("() => { window.__mk.state.libId = null; window.__mk.state.name = 'Карта два'; }")
    pg.click("#libSave"); pg.wait_for_timeout(200)
    pg.fill("#modal input", "Карта два"); pg.click("#modalOk"); pg.wait_for_timeout(250)
    assert pg.locator(".lib-item").count() == 2, "две карты не сохранились"

    # ---------- 3. архив всех карт ----------
    with pg.expect_download() as dl:
        pg.click("#libExportAll")
    backup = dl.value
    bname = backup.suggested_filename
    print("архив:", bname)
    assert bname.endswith(".json"), f"плохое имя архива: {bname}"
    bpath = backup.path()
    pack = json.load(open(bpath, encoding="utf-8"))
    assert pack.get("kind") == "library", "в архиве нет kind=library"
    assert len(pack["maps"]) == 2, f"в архиве {len(pack['maps'])} карт вместо 2"
    assert all(m.get("data", {}).get("nodes") for m in pack["maps"]), "карты без данных"

    # ---------- 4. импорт архива в пустую библиотеку ----------
    pg.evaluate("() => localStorage.removeItem('mindmap-lib-v1')")
    pg.set_input_files("#fileInput", bpath)
    pg.wait_for_timeout(500)
    assert pg.locator(".lib-item").count() == 2, "архив не загрузился"
    names = " ".join(pg.locator(".li-name").all_inner_texts())
    assert "Карта один" in names and "Карта два" in names, f"имена после импорта: {names}"

    # ---------- 5. повторный импорт не плодит дубликаты ----------
    pg.set_input_files("#fileInput", bpath)
    pg.wait_for_timeout(400)
    assert pg.locator(".lib-item").count() == 2, "повторный импорт создал дубликаты"

    # ---------- 6. экспорт одной карты: имя с датой ----------
    with pg.expect_download() as dl2:
        pg.click("#libExport")
    one = dl2.value
    print("карта:", one.suggested_filename)
    assert re.match(r"^.+\d{4}-\d{2}-\d{2}\.json$", one.suggested_filename), one.suggested_filename
    one_pack = json.load(open(one.path(), encoding="utf-8"))
    assert one_pack["app"] == "mindmap-kids" and "state" in one_pack, "неверный формат файла карты"

    # ---------- 7. импорт одной карты ставит её как текущую ----------
    pg.click("#libClose"); pg.wait_for_timeout(200)
    pg.set_input_files("#fileInput", one.path())
    pg.wait_for_timeout(400)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(400)
    assert pg.evaluate("() => window.__mk.state.libId") is None, "libId должен сброситься"
    assert pg.evaluate("() => !!window.__mk.state.nodes") is True

    b.close()

print("CONSOLE ERRORS:", errors if errors else "none")
print("ALL TESTS PASSED")
