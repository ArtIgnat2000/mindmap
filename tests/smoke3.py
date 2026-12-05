"""Плотная карта (27 мест): линии не входят в карточки + библиотека карт + файлы.
Запуск: python3 tests/smoke3.py"""
from playwright.sync_api import sync_playwright
import json, os

APP = os.path.join(os.path.dirname(__file__), "..", "mindmap-kids.html")
errors = []

def violations(pg):
    """Сколько точек линий попадают внутрь любых карточек (с зазором 2px)."""
    return pg.evaluate("""() => {
      const st = window.__mk.state;
      const boxes = Object.values(st.nodes)
        .filter(n => n._el && n._el.isConnected && n._x !== undefined)
        .map(n => ({x: n._x - n._w/2 + 2, y: n._y - n._h/2 + 2, w: n._w - 4, h: n._h - 4}));
      const paths = [...document.querySelectorAll('#links path')];
      let bad = 0, samples = 0;
      for (const p of paths){
        const L = p.getTotalLength();
        for (let t = 0; t <= L; t += 3){
          const pt = p.getPointAtLength(t);
          const x = pt.x - 4000, y = pt.y - 4000;
          samples++;
          for (const b of boxes){
            if (x > b.x && x < b.x + b.w && y > b.y && y < b.y + b.h){ bad++; break; }
          }
        }
      }
      const overlaps = [];
      const nodes = Object.values(st.nodes).filter(n => n._el && n._el.isConnected && n._x !== undefined);
      for (let i=0;i<nodes.length;i++) for (let j=i+1;j<nodes.length;j++){
        const a=nodes[i], b=nodes[j];
        const ox = Math.min(a._x+a._w/2, b._x+b._w/2) - Math.max(a._x-a._w/2, b._x-b._w/2);
        const oy = Math.min(a._y+a._h/2, b._y+b._h/2) - Math.max(a._y-a._h/2, b._y-b._h/2);
        if (ox>0 && oy>0) overlaps.push(a.text+" / "+b.text);
      }
      return {bad, samples, paths: paths.length, boxes: boxes.length, overlaps};
    }""")

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1440,"height":900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto("file://" + os.path.abspath(APP))
    pg.wait_for_timeout(900)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(200)

    # ---------- 1. ЛИНИИ на плотной карте ----------
    pg.click("#btnTasks"); pg.wait_for_timeout(300)
    pg.locator(".task-card").nth(1).click(); pg.wait_for_timeout(400)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(300)
    for i in range(27):
        pg.locator(".ccard").nth(i).click(); pg.wait_for_timeout(60)
    pg.wait_for_timeout(500)
    v = violations(pg)
    print("LINKS dense map:", v)
    assert v["paths"] == 33, f"expected 33 links, got {v['paths']}"
    assert v["bad"] == 0, f"lines penetrate cards: {v['bad']} violations"
    assert v["overlaps"] == [], f"cards overlap: {v['overlaps']}"

    # ---------- 2. БИБЛИОТЕКА: сохранить / список / переименовать ----------
    pg.click("#btnLib"); pg.wait_for_timeout(300)
    assert pg.locator("#libPanel.on").count() == 1, "lib panel did not open"
    assert "Пока нет сохранённых" in pg.locator("#libList").inner_text(), "empty state missing"
    pg.click("#libSave"); pg.wait_for_timeout(250)
    assert pg.is_visible("#modal input"), "save modal missing"
    pg.fill("#modal input", "Тестовая карта")
    pg.click("#modalOk"); pg.wait_for_timeout(300)
    assert pg.locator(".lib-item").count() == 1, "lib item not created"
    assert "Сохранено" in pg.locator("#toast").inner_text()
    assert "Тестовая карта" in pg.locator(".li-name").inner_text()

    pg.click("#libClose"); pg.wait_for_timeout(250)
    pg.locator(".node.root").click(); pg.wait_for_timeout(120)
    pg.click('#toolbar button[data-act="add"]'); pg.wait_for_timeout(150)
    pg.fill("#modal input", "Новая мысль"); pg.click("#modalOk"); pg.wait_for_timeout(250)
    ideas_after_add = pg.evaluate("() => Object.keys(window.__mk.state.nodes).length")
    pg.click("#btnLib"); pg.wait_for_timeout(250)
    pg.click("#libSave"); pg.wait_for_timeout(250)
    assert pg.input_value("#modal input") == "Тестовая карта", "name not prefilled"
    pg.click("#modalOk"); pg.wait_for_timeout(300)
    assert pg.locator(".lib-item").count() == 1, "duplicate entry created"

    pg.locator('.lib-item [data-a="ren"]').click(); pg.wait_for_timeout(250)
    pg.fill("#modal input", "Моя карта NN")
    pg.click("#modalOk"); pg.wait_for_timeout(300)
    assert "Моя карта NN" in pg.locator(".li-name").inner_text(), "rename failed"

    # ---------- 3. ЭКСПОРТ файлом ----------
    with pg.expect_download() as dl:
        pg.click("#libExport")
    download = dl.value
    fname = download.suggested_filename
    print("downloaded:", fname)
    assert fname.endswith(".json"), f"bad filename: {fname}"
    fpath = download.path()
    pack = json.load(open(fpath, encoding="utf-8"))
    assert pack["app"] == "mindmap-kids" and pack["name"] == "Моя карта NN", "pack fields"
    exported_nodes = len(pack["state"]["nodes"])
    assert exported_nodes == ideas_after_add, f"nodes in file {exported_nodes} != {ideas_after_add}"

    # ---------- 4. ИМПОРТ из файла ----------
    pg.click("#libClose"); pg.wait_for_timeout(200)
    pg.locator(".node.root").click(); pg.wait_for_timeout(120)
    pg.click('#toolbar button[data-act="add"]'); pg.wait_for_timeout(150)
    pg.fill("#modal input", "Лишняя мысль"); pg.click("#modalOk"); pg.wait_for_timeout(250)
    assert pg.evaluate("() => Object.keys(window.__mk.state.nodes).length") == ideas_after_add + 1
    pg.click("#btnLib"); pg.wait_for_timeout(250)
    pg.set_input_files("#fileInput", fpath)
    pg.wait_for_timeout(400)
    if pg.is_visible("#modal"):
        pg.click("#modalOk"); pg.wait_for_timeout(400)
    assert pg.evaluate("() => Object.keys(window.__mk.state.nodes).length") == exported_nodes, "import failed"
    assert pg.evaluate("() => window.__mk.state.name") == "Моя карта NN", "import name failed"
    assert pg.evaluate("() => window.__mk.state.libId") is None, "libId must reset after import"
    v1 = violations(pg)
    assert v1["bad"] == 0, f"post-import violations {v1}"

    # ---------- 5. ОТКРЫТЬ из библиотеки ----------
    pg.locator(".node.d1").first.click(); pg.wait_for_timeout(150)
    pg.click('#toolbar button[data-act="del"]'); pg.wait_for_timeout(250)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(300)
    count_deleted = pg.evaluate("() => Object.keys(window.__mk.state.nodes).length")
    assert count_deleted == exported_nodes - 1, "delete failed"
    pg.click("#btnLib"); pg.wait_for_timeout(250)
    pg.locator(".lib-item .li-main").click(); pg.wait_for_timeout(300)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(400)
    assert pg.evaluate("() => Object.keys(window.__mk.state.nodes).length") == exported_nodes, "open from lib failed"
    assert pg.evaluate("() => window.__mk.state.name") == "Моя карта NN"
    assert pg.locator("#libPanel.on").count() == 0, "lib should close after open"
    v2 = violations(pg)
    assert v2["bad"] == 0, f"post-open violations {v2}"

    # ---------- 6. УДАЛИТЬ из библиотеки ----------
    pg.click("#btnLib"); pg.wait_for_timeout(250)
    pg.locator('.lib-item [data-a="del"]').click(); pg.wait_for_timeout(250)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(300)
    assert pg.locator(".lib-item").count() == 0, "delete from lib failed"
    assert "Пока нет сохранённых" in pg.locator("#libList").inner_text()
    assert pg.evaluate("() => window.__mk.state.libId") is None

    # ---------- 7. libId переживает перезагрузку ----------
    pg.click("#libSave"); pg.wait_for_timeout(250)
    pg.fill("#modal input", "Вторая карта"); pg.click("#modalOk"); pg.wait_for_timeout(300)
    pg.reload(); pg.wait_for_timeout(800)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(200)
    assert pg.evaluate("() => window.__mk.state.libId") is not None, "libId lost on reload"
    assert pg.evaluate("() => window.__mk.state.name") == "Вторая карта"
    pg.click("#btnLib"); pg.wait_for_timeout(250)
    assert pg.locator(".lib-item").count() == 1
    assert "cur" in (pg.locator(".lib-item").first.get_attribute("class") or ""), "current map not marked"

    b.close()

print("CONSOLE ERRORS:", errors if errors else "none")
print("ALL TESTS PASSED")
