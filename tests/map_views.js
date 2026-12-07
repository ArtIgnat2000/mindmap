// Вид карты: схема (лучи / кости) и оформление (цвет / раскраска).
// Запуск:  npm i jsdom && node tests/map_views.js
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');
const APP = path.join(__dirname, '..', 'mindmap-kids.html');
let fails = 0;
const ok = (c, name, extra = '') => {
  console.log((c ? '  ok   ' : '  FAIL ') + name + (extra ? ' — ' + extra : ''));
  if (!c) fails++;
};

// jsdom не считает размеры — подставляем оценку по новой карточке:
// иконка в строку с текстом, 15.5px, max-width 216
function sizePatch(w){
  const proto = w.HTMLElement.prototype;
  const CH = 8.4, ICON = 24, PAD = 28;
  const text = el => (el.textContent || '').trim();
  const hasPic = el => !!(el.querySelector && el.querySelector('.n-pic'));
  Object.defineProperty(proto, 'offsetWidth', { configurable:true, get(){
    if (!(this.classList && this.classList.contains('node'))) return 0;
    const maxW = this.classList.contains('root') ? 320 : 216;
    return Math.min(maxW, PAD + (hasPic(this) ? ICON + 7 : 0) + text(this).length * CH);
  }});
  Object.defineProperty(proto, 'offsetHeight', { configurable:true, get(){
    if (!(this.classList && this.classList.contains('node'))) return 0;
    const w = this.offsetWidth, icon = hasPic(this) ? ICON : 0;
    const avail = Math.max(40, w - PAD - (icon ? icon + 7 : 0));
    const lines = Math.max(1, Math.ceil(text(this).length * CH / avail));
    return 14 + Math.max(icon, lines * 20.5);
  }});
}

const dom = new JSDOM(fs.readFileSync(APP, 'utf8'), {
  runScripts:'dangerously', pretendToBeVisual:true, url:'http://localhost/mindmap-kids.html',
  beforeParse(w){ sizePatch(w); },
});
const { window } = dom, doc = window.document;
const click = el => el.dispatchEvent(new window.MouseEvent('click', { bubbles:true }));
const act = () => doc.querySelector('.g-act');
const pos = () => Object.values(window.__mk.state.nodes).map(n => ({ t:n.text, x:n._x, y:n._y, d:n.parent }));

setTimeout(() => {
  // карта из мастера
  click(doc.getElementById('btnGuide'));
  click(act());
  for (let i = 0; i < 40; i++){
    const a = act();
    if (!a || a.disabled) break;
    click(a);
    if (/Готово/.test(doc.querySelector('.g-card h3').textContent)) break;
  }
  click(doc.getElementById('gClose'));

  ok(window.__mk.state.style === 'radial', 'по умолчанию схема «лучи»', window.__mk.state.style);
  ok(window.__mk.state.skin === 'color', 'по умолчанию оформление «цвет»', window.__mk.state.skin);

  const rb = pos().filter(n => n.d === window.__mk.state.root);
  ok(rb.length >= 4, 'ветки на карте есть', rb.length);
  ok(rb.some(n => n.x < 0) && rb.some(n => n.x > 0), 'в «лучах» ветки расходятся в разные стороны');

  // --- схема «кости»: одна кнопка, один тап ---
  const schemeBtn = doc.getElementById('viewScheme');
  ok(!!schemeBtn, 'кнопка схемы есть на карте');
  ok(schemeBtn.getAttribute('aria-pressed') === 'false', 'по умолчанию нажата схема «лучи»');
  click(schemeBtn);
  ok(window.__mk.state.style === 'fish', 'тап по кнопке схемы включает «кости»', window.__mk.state.style);
  ok(schemeBtn.getAttribute('aria-pressed') === 'true', 'кнопка схемы показывает «кости»');
  ok(schemeBtn.classList.contains('alt'), 'кнопка схемы подсвечена');

  // ветки расходятся от центра равномерно во все стороны: у каждой свой сектор
  const fb = pos().filter(n => n.d === window.__mk.state.root);
  const angs = fb.map(n => (Math.atan2(n.y, n.x) * 180 / Math.PI + 360) % 360).sort((p, q) => p - q);
  const gaps = angs.map((a, i) => ((angs[(i + 1) % angs.length] - a) + 360) % 360);
  const want = 360 / fb.length;
  ok(gaps.every(g => Math.abs(g - want) < want * 0.35), 'ветки расходятся равномерно во все стороны',
     angs.map(a => Math.round(a) + '°').join(' '));
  const rad = fb.map(n => Math.atan2(n.y, n.x));
  ok(rad.every(a => rad.some(b => Math.abs(Math.abs(b - a) - Math.PI) < 0.2)),
     'ветки идут парами — напротив друг друга');
  ok(fb.some(n => n.x < 0) && fb.some(n => n.x > 0) && fb.some(n => n.y < 0) && fb.some(n => n.y > 0),
     'ветки есть во всех четырёх сторонах — ни одна не уходит «только вправо»');
  ok(Math.max(...gaps) < 180, 'между ветками нет пустой половины', Math.round(Math.max(...gaps)) + '°');

  const all = pos();
  const root = all.find(n => !n.d);
  ok(root && root.x === 0 && root.y === 0, 'центр стоит в начале координат');

  // косточки: пункты дальше своей ветки
  const firstBranch = fb[0];
  const bones = all.filter(n => n.d && n.d !== window.__mk.state.root && n.d === fb[0].d);
  ok(bones.length === 0 || bones.every(n => Math.hypot(n.x, n.y) > Math.hypot(firstBranch.x, firstBranch.y)),
     'пункты стоят дальше ветки от центра');

  // ни одна пара карточек не наезжает друг на друга
  let overlaps = 0;
  const sizes = {};
  [...doc.querySelectorAll('#nodes .node')].forEach(el => {
    sizes[el.dataset.id] = { w: el.offsetWidth, h: el.offsetHeight };
  });
  const ids = Object.values(window.__mk.state.nodes);
  for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++){
    const a = ids[i], b = ids[j];
    const sa = sizes[a.id], sb = sizes[b.id];
    if (!sa || !sb) continue;
    const ox = Math.min(a._x + sa.w/2, b._x + sb.w/2) - Math.max(a._x - sa.w/2, b._x - sb.w/2);
    const oy = Math.min(a._y + sa.h/2, b._y + sb.h/2) - Math.max(a._y - sa.h/2, b._y - sb.h/2);
    if (ox > 2 && oy > 2) overlaps++;
  }
  ok(overlaps === 0, 'в схеме «кости» карточки не пересекаются', overlaps);

  // линии: рёбра и косточки
  const lines = doc.querySelectorAll('#links line');
  const bones2 = doc.querySelectorAll('#links path');
  ok(lines.length === fb.length, 'на каждую ветку — своё ребро', lines.length);
  ok(bones2.length >= 20, 'косточки к пунктам нарисованы', bones2.length);

  // карточки висят по обе стороны своего ребра — как косточки у рыбы
  const rootId = window.__mk.state.root;
  const allN = Object.values(window.__mk.state.nodes);
  const branches = allN.filter(n => n.parent === rootId);
  const bothSides = branches.every(br => {
    const len = Math.hypot(br._x, br._y) || 1, dx = br._x / len, dy = br._y / len;
    const cross = allN.filter(n => n._rib === br.id && n.id !== br.id)
                       .map(n => dx * n._y - dy * n._x);
    return cross.some(c => c > 30) && cross.some(c => c < -30);
  });
  ok(bothSides, 'у каждой ветки карточки по обе стороны ребра');

  // ребро не торчит далеко за последнюю косточку
  const maxTail = Math.max(...[...doc.querySelectorAll('#links line')].map(ln => {
    const x2 = +ln.getAttribute('x2') - 4000, y2 = +ln.getAttribute('y2') - 4000;
    const len = Math.hypot(x2, y2), dx = x2 / len, dy = y2 / len;
    const br = ids.find(n => n.parent === rootId &&
      Math.abs(Math.atan2(n._y, n._x) - Math.atan2(dy, dx)) < 0.2);
    if (!br) return 0;
    const proj = Math.max(...ids.filter(n => n._rib === br.id).map(n => n._x * dx + n._y * dy));
    return len - proj;
  }));
  ok(maxTail < 90, 'ребро заканчивается у последней косточки, без длинного хвоста', Math.round(maxTail));

  // --- оформление «раскраска» ---
  const skinBtn = doc.getElementById('viewSkin');
  click(skinBtn);
  ok(window.__mk.state.skin === 'ink', 'оформление переключилось на «раскраску»', window.__mk.state.skin);
  ok(doc.body.classList.contains('ink'), 'на body появился класс ink — срабатывает ч/б стиль');
  ok(skinBtn.getAttribute('aria-pressed') === 'true', 'кнопка оформления показывает «раскраску»');

  click(skinBtn);
  ok(window.__mk.state.skin === 'color', 'повторный тап возвращает цвет', window.__mk.state.skin);
  ok(!doc.body.classList.contains('ink'), 'возврат к цвету снимает класс ink');

  // --- сохранение выбора ---
  click(skinBtn);
  const saved = JSON.parse(window.localStorage.getItem('mindmap-kid-v1'));
  ok(saved.style === 'fish' && saved.skin === 'ink', 'выбор схемы и оформления сохраняется', saved.style + '/' + saved.skin);

  const dom2 = new JSDOM(fs.readFileSync(APP, 'utf8'), {
    runScripts:'dangerously', pretendToBeVisual:true, url:'http://localhost/mindmap-kids.html',
    beforeParse(w){ sizePatch(w); w.localStorage.setItem('mindmap-kid-v1', JSON.stringify(saved)); },
  });
  setTimeout(() => {
    const w2 = dom2.window;
    ok(w2.__mk.state.style === 'fish' && w2.__mk.state.skin === 'ink', 'после перезагрузки вид сохраняется',
       w2.__mk.state.style + '/' + w2.__mk.state.skin);
    ok(w2.document.body.classList.contains('ink'), 'после перезагрузки карта сразу в «раскраске»');
    ok(w2.document.getElementById('viewScheme').getAttribute('aria-pressed') === 'true' &&
       w2.document.getElementById('viewSkin').getAttribute('aria-pressed') === 'true',
       'кнопки вида показывают сохранённый выбор');

    console.log(fails ? `\n${fails} проверка(и) не прошли` : '\nвсе проверки прошли');
    process.exit(fails ? 1 : 0);
  }, 160);
}, 100);
