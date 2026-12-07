// Перетаскивание карточек руками: позиция запоминается, линии тянутся за карточкой.
// Запуск:  npm i jsdom && node tests/map_drag.js
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');
const APP = path.join(__dirname, '..', 'mindmap-kids.html');
let fails = 0;
const ok = (c, name, extra = '') => {
  console.log((c ? '  ok   ' : '  FAIL ') + name + (extra ? ' — ' + extra : ''));
  if (!c) fails++;
};

// jsdom не считает размеры — подставляем оценку по карточке (значок в строку, 15.5 px)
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

function makeDom(saved){
  return new JSDOM(fs.readFileSync(APP, 'utf8'), {
    runScripts:'dangerously', pretendToBeVisual:true, url:'http://localhost/mindmap-kids.html',
    beforeParse(w){
      sizePatch(w);
      if (saved) w.localStorage.setItem('mindmap-kid-v1', JSON.stringify(saved));
    },
  });
}

const dom = makeDom(null);
const { window } = dom, doc = window.document;
const click = el => el.dispatchEvent(new window.MouseEvent('click', { bubbles:true }));
const pointer = (el, type, x, y) => {
  const ev = new window.MouseEvent(type, { bubbles:true, cancelable:true, clientX:x, clientY:y, button:0 });
  el.dispatchEvent(ev);
};
const act = () => doc.querySelector('.g-act');

setTimeout(() => {
  // карта из мастера + схема «кости» (там больше всего карточек)
  click(doc.getElementById('btnGuide'));
  click(act());
  for (let i = 0; i < 40; i++){
    const a = act();
    if (!a || a.disabled) break;
    click(a);
    if (/Готово/.test(doc.querySelector('.g-card h3').textContent)) break;
  }
  click(doc.getElementById('gClose'));
  click(doc.getElementById('viewScheme'));

  const S = window.__mk.state;
  const el = [...doc.querySelectorAll('#nodes .node')].find(e => e.dataset.id !== S.root && S.nodes[e.dataset.id].parent !== S.root);
  ok(!!el, 'есть карточка, которую можно тащить');
  const id = el.dataset.id, n = S.nodes[id];
  const x0 = n._x, y0 = n._y;
  const linksBefore = doc.getElementById('links').innerHTML;
  const otherId = Object.keys(S.nodes).find(k => k !== id && k !== S.root);
  const otherX = S.nodes[otherId]._x;

  // --- тащим пальцем/мышью ---
  pointer(el, 'pointerdown', 300, 300);
  ok(el.classList.contains('dragging'), 'карточка «взялась» — видно по курсору');
  pointer(el, 'pointermove', 420, 380);
  ok(n._x > x0 && n._y > y0, 'карточка поехала за пальцем', `${Math.round(n._x)}/${Math.round(n._y)}`);
  const kx = Math.round((n._x - x0) / (n._y - y0) * 10) / 10;
  ok(Math.abs(kx - 1.5) < 0.15, 'смещение считается в масштабе карты, а не экрана', kx);
  ok(doc.getElementById('links').innerHTML !== linksBefore, 'линии перерисовались под новое место');
  ok(typeof n.fx === 'number' && typeof n.fy === 'number', 'позиция записана в карточку');
  ok(S.nodes[otherId]._x === otherX, 'соседние карточки не сдвинулись');

  pointer(el, 'pointerup', 420, 380);
  ok(!el.classList.contains('dragging'), 'после отпускания карточка «отпущена»');

  // клик сразу после перетаскивания не должен выбирать карточку
  click(el);
  const selEl = doc.querySelector('#nodes .node.sel');
  ok(!selEl || selEl.dataset.id !== id, 'после перетаскивания клик не выбирает карточку');

  // --- сохранение ---
  const saved = JSON.parse(window.localStorage.getItem('mindmap-kid-v1'));
  ok(saved.nodes[id] && typeof saved.nodes[id].fx === 'number', 'ручная позиция попала в сохранение',
     saved.nodes[id] && saved.nodes[id].fx);

  const dom2 = makeDom(saved);
  setTimeout(() => {
    const w2 = dom2.window, S2 = w2.__mk.state, n2 = S2.nodes[id];
    ok(n2 && Math.abs(n2._x - saved.nodes[id].fx) < 1 && Math.abs(n2._y - saved.nodes[id].fy) < 1,
       'после перезагрузки карточка стоит там, где её оставили',
       `${Math.round(n2._x)}/${Math.round(n2._y)} против ${saved.nodes[id].fx}/${saved.nodes[id].fy}`);
    const el2 = [...w2.document.querySelectorAll('#nodes .node')].find(e => e.dataset.id === id);
    ok(el2 && el2.style.left === Math.round(n2._x) + 'px', 'карточка нарисована по ручной позиции', el2 && el2.style.left);

    // --- кнопка «разложить заново» ---
    w2.document.getElementById('mapAuto').dispatchEvent(new w2.MouseEvent('click', { bubbles:true }));
    const after = w2.__mk.state.nodes[id];
    ok(typeof after.fx !== 'number', 'кнопка «разложить» снимает ручные позиции');
    ok(w2.document.getElementById('toast').textContent.length > 0, 'видно подтверждение',
       w2.document.getElementById('toast').textContent);

    console.log(fails ? `\n${fails} проверка(и) не прошли` : '\nвсе проверки прошли');
    process.exit(fails ? 1 : 0);
  }, 200);
}, 100);
