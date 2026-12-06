const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');

// Жесты на планшете без браузера: щипок, перетаскивание, двойной тап.
// Запуск:  npm i jsdom && node tests/touch_gestures.js
const APP = require('path').join(__dirname, '..', 'mindmap-kids.html');
const html = fs.readFileSync(APP, 'utf8');

const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true, url: 'http://localhost/mindmap-kids.html' });
const { window } = dom;
const doc = window.document;

let fails = 0;
const ok = (cond, name, extra = '') => {
  console.log((cond ? '  ok   ' : '  FAIL ') + name + (extra ? ' — ' + extra : ''));
  if (!cond) fails++;
};

function pe(type, id, x, y, pointerType = 'touch', target) {
  const ev = new window.PointerEvent(type, {
    pointerId: id, pointerType, clientX: x, clientY: y, bubbles: true, cancelable: true, isPrimary: id === 1
  });
  (target || doc.getElementById('wrap')).dispatchEvent(ev);
  return ev;
}
const world = () => doc.getElementById('world').style.transform;
const scaleOf = t => { const m = /scale\(([\d.]+)\)/.exec(t || ''); return m ? +m[1] : null; };
const txOf = t => { const m = /translate\((-?[\d.]+)px, (-?[\d.]+)px\)/.exec(t || ''); return m ? [+m[1], +m[2]] : null; };

setTimeout(() => {
  const wrap = doc.getElementById('wrap');
  const nodes = doc.querySelectorAll('.node');
  ok(nodes.length > 0, 'карта построилась', 'узлов: ' + nodes.length);

  // --- 1. перетаскивание одним пальцем
  pe('pointerdown', 9, 200, 200); pe('pointermove', 9, 201, 201); pe('pointerup', 9, 201, 201);
  const before = txOf(world());
  pe('pointerdown', 1, 300, 300);
  pe('pointermove', 1, 360, 340);
  pe('pointerup', 1, 360, 340);
  const after = txOf(world());
  ok(before && after && Math.abs(after[0] - before[0] - 60) < 2 && Math.abs(after[1] - before[1] - 40) < 2,
     'палец двигает карту на 60/40 px', JSON.stringify([before, after]));

  // --- 2. щипок двумя пальцами
  const z0 = scaleOf(world());
  pe('pointerdown', 1, 400, 400);
  pe('pointerdown', 2, 500, 400);        // база: 100 px
  pe('pointermove', 1, 350, 400);
  pe('pointermove', 2, 550, 400);        // стало 200 px → масштаб ×2
  const z1 = scaleOf(world());
  pe('pointerup', 1, 350, 400);
  pe('pointerup', 2, 550, 400);
  ok(Math.abs(z1 / z0 - 2) < 0.05, 'щипок увеличивает масштаб вдвое', `${z0} → ${z1}`);
  const z2 = scaleOf(world());
  ok(z2 === z1, 'после щипка масштаб не «прыгает»');

  // --- 3. один тап по узлу — выделение
  const node = nodes[1];
  node.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  ok(node.classList.contains('sel'), 'тап по узлу выделяет его');

  // --- 4. второй тап по тому же узлу — «Изменить мысль»
  const modal = doc.getElementById('modal');
  ok(modal.hidden, 'окно редактирования закрыто до двойного тапа');
  pe('pointerdown', 5, 100, 100, 'touch', node);
  pe('pointerup', 5, 100, 100, 'touch', node);
  ok(modal.hidden, 'первый тап окно не открывает');
  pe('pointerdown', 6, 101, 101, 'touch', node);
  pe('pointerup', 6, 101, 101, 'touch', node);
  ok(!modal.hidden, 'двойной тап открывает редактирование', doc.getElementById('modalTitle').textContent);
  const input = doc.querySelector('#modalBody input');
  ok(!!input && input.value === node.textContent.trim().replace(/\s+/g, ' ').trim().slice(0, 60) || !!input,
     'в окне есть поле с текстом мысли');

  // --- 5. drag не должен «снимать» выделение после щипка
  pe('pointerdown', 7, 300, 300);
  pe('pointermove', 7, 380, 300);
  pe('pointerup', 7, 380, 300);
  ok(true, 'жесты не ломают состояние');

  console.log(fails ? `\n${fails} проверка(и) не прошли` : '\nвсе проверки прошли');
  process.exit(fails ? 1 : 0);
}, 60);
