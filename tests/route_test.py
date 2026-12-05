"""Юнит-тест обхода линий: загораживающая карточка, глухой барьер, свободная прямая.
Запуск: python3 tests/route_test.py"""
from playwright.sync_api import sync_playwright
import os

APP = os.path.join(os.path.dirname(__file__), "..", "mindmap-kids.html")

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1400,"height":900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + os.path.abspath(APP))
    pg.wait_for_timeout(700)
    if pg.is_visible("#modal"): pg.click("#modalOk"); pg.wait_for_timeout(200)

    def measure(P, C, others):
        return pg.evaluate("""([P, C, others]) => {
          const mk = o => ({id:o.id, _x:o.x, _y:o.y, _w:o.w, _h:o.h});
          const Pm = mk(P), Cm = mk(C), Om = others.map(mk);
          const all = [Pm, Cm, ...Om];
          const d = window.__mk.edgePathStr(Pm, Cm, all);
          const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
          const path = document.createElementNS('http://www.w3.org/2000/svg','path');
          path.setAttribute('d', d);
          svg.appendChild(path); svg.style.cssText='position:absolute;width:0;height:0;visibility:hidden';
          document.body.appendChild(svg);
          const L = path.getTotalLength();
          const boxes = all.map(n => { const g = window.__mk.boxOf(n); return {x:g.x+2,y:g.y+2,w:g.w-4,h:g.h-4}; });
          let inside = 0, maxDev = 0;
          const sy = 13.15;  // y прямой между центрами (обрезанной у краёв)
          for (let t=0;t<=L;t+=2){
            const pt = path.getPointAtLength(t);
            maxDev = Math.max(maxDev, Math.abs(pt.y - sy));
            for (const bx of boxes){
              if (pt.x>bx.x&&pt.x<bx.x+bx.w&&pt.y>bx.y&&pt.y<bx.y+bx.h){ inside++; break; }
            }
          }
          svg.remove();
          return { d, inside, len: Math.round(L), maxDev: Math.round(maxDev), curved: d.includes('Q') };
        }""", [P, C, others])

    P = {"id":"p","x":0,"y":0,"w":140,"h":48}
    C = {"id":"c","x":500,"y":0,"w":140,"h":48}

    # 1) один блокер на прямой — объезд
    r1 = measure(P, C, [{"id":"o1","x":250,"y":-20,"w":150,"h":70}])
    print("case1 blocked:", {k:r1[k] for k in ("inside","len","maxDev","curved")})
    assert r1["inside"] == 0, "path enters card"
    assert r1["curved"], "should be routed with rounded corners"
    assert r1["maxDev"] > 8, "no visible detour"

    # 2) глухой барьер из двух карточек — длинный объезд
    r2 = measure(P, C, [
        {"id":"o1","x":250,"y":-20,"w":150,"h":70},
        {"id":"o2","x":250,"y":60,"w":150,"h":70}])
    print("case2 wall:", {k:r2[k] for k in ("inside","len","maxDev","curved")})
    assert r2["inside"] == 0, "wall: path enters card"
    assert 350 < r2["len"] < 700, f"wall: unexpected length {r2['len']}"
    assert r2["maxDev"] > 60, f"wall: detour too small {r2['maxDev']}"

    # 3) прямая свободна — дуга не входит в далёкую карточку
    r3 = measure(P, C, [{"id":"o","x":250,"y":260,"w":150,"h":70}])
    print("case3 clear:", {k:r3[k] for k in ("inside","len","maxDev","curved")})
    assert r3["inside"] == 0, "bow enters card"
    assert r3["curved"], "clear case should be bow"
    assert r3["len"] < 700, "bow too long"
    assert not errs, errs
    b.close()
print("ROUTE TESTS PASSED")
