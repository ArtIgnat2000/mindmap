"""Линии не пропадают при любом числе веток.

Баг: координаты вида 1e-14 ломали shiftPath — путь не сдвигался на OFF и линия
уезжала в невидимую область. Проверяем 1..10 веток и сам shiftPath.
Запуск: python3 tests/smoke5.py
"""
from playwright.sync_api import sync_playwright
import os

APP = os.path.join(os.path.dirname(__file__), "..", "mindmap-kids.html")
errors = []

REPORT = """() => {
  const paths = [...document.querySelectorAll('#links path')];
  let bad = 0, nearZero = 0;
  for (const p of paths){
    const d = p.getAttribute('d') || '';
    if (/NaN/.test(d) || /e[-+]/i.test(d)){ bad++; continue; }
    const nums = (d.match(/-?\\d*\\.?\\d+/g) || []).map(Number);
    for (let i = 0; i < nums.length; i += 2) if (Math.abs(nums[i]) < 1000) nearZero++;
  }
  return { paths: paths.length, bad, nearZero, nodes: Object.keys(window.__mk.state.nodes).length };
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1400, "height": 900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto("file://" + os.path.abspath(APP))
    pg.wait_for_timeout(900)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(200)

    # ---------- shiftPath понимает экспоненциальную запись ----------
    shifted = pg.evaluate("() => window.__mk.shiftPath('M 1.2e-14 -3 Q 5 6 7 8', 4000, 4000)").strip()
    print("shiftPath:", shifted)
    assert shifted.startswith("M 4000 3997"), shifted
    assert "e-" not in shifted and "e+" not in shifted, shifted

    # ---------- от 1 до 10 веток: все линии на месте ----------
    for n in range(1, 11):
        pg.locator(".node.root").click(); pg.wait_for_timeout(80)
        pg.click('#toolbar button[data-act="add"]'); pg.wait_for_timeout(120)
        pg.fill("#modal input", f"Ветка {n}")
        pg.click("#modalOk"); pg.wait_for_timeout(180)
        rep = pg.evaluate(REPORT)
        print(f"веток {n}: {rep}")
        assert rep["bad"] == 0, f"веток {n}: битые пути {rep['bad']}"
        assert rep["nearZero"] == 0, f"веток {n}: линии уехали к нулю ({rep['nearZero']})"
        assert rep["paths"] == rep["nodes"] - 1, f"веток {n}: {rep['paths']} линий на {rep['nodes']} узлов"

    # ---------- плотная карта: 27 мест ----------
    pg.click("#btnTasks"); pg.wait_for_timeout(300)
    pg.locator(".task-card").nth(1).click(); pg.wait_for_timeout(400)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(300)
    for i in range(27):
        pg.locator(".ccard").nth(i).click(); pg.wait_for_timeout(40)
    pg.wait_for_timeout(500)
    rep = pg.evaluate(REPORT)
    print("плотная карта:", rep)
    assert rep["paths"] == 33, f"ожидали 33 линии, получили {rep['paths']}"
    assert rep["bad"] == 0 and rep["nearZero"] == 0, rep

    b.close()

print("CONSOLE ERRORS:", errors if errors else "none")
print("ALL TESTS PASSED")
