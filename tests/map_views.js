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

// jsdom не считает размеры — подставляем оценку, чтобы раскладка работала
function sizePatch(w){
  const proto = w.HTMLElement.prototype;
  const isNode = el => el.classList && el.classList.contains('node');
  Object.defineProperty(proto, 'offsetWidth', { configurable:true, get(){
    if (!isNode(this)) return 0;
    const t = (this.textContent || '').trim();
    return Math.min(190, 30 + Math.min(22, Math.max(8, t.length)) * 7.2);
  }});
  Object.defineProperty(proto, 'offsetHeight', { configurable:true, get(){
    if (!isNode(this)) return 0;
    const t = (this.textContent || '').trim();
    return 20 + (t.length > 22 ? 2 : 1) * 19 + (this.querySelector && this.querySelector('.n-pic') ? 30 : 0);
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

  const fb = pos().filter(n => n.d === window.__mk.state.root);
  ok(fb.every(n => n.x > 0), 'в «костях» все ветки выходят вправо', fb.map(n => Math.round(n.x)).join(','));
  ok(fb.some(n => n.y < 0) && fb.some(n => n.y > 0), 'ветки идут и вверх, и вниз');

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
