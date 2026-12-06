const fs = require('fs');
const { JSDOM } = require('jsdom');
// Мастер-ассистент: шаги, добавление веток и карточек, счётчики, вкладки.
// Запуск:  npm i jsdom && node tests/guide_wizard.js
const require_path = require('path');
const APP = require_path.join(__dirname, '..', 'mindmap-kids.html');
const dom = new JSDOM(fs.readFileSync(APP, 'utf8'), { runScripts:'dangerously', pretendToBeVisual:true, url:'http://localhost/mindmap-kids.html' });
const { window } = dom, doc = window.document;
let fails = 0;
const ok = (c, name, extra='') => { console.log((c?'  ok   ':'  FAIL ')+name+(extra?' — '+extra:'')); if(!c) fails++; };
const click = el => el.dispatchEvent(new window.MouseEvent('click', { bubbles:true }));
const nodesText = () => [...doc.querySelectorAll('#nodes .node')].map(n => n.textContent.trim());
const act = () => doc.querySelector('.g-act');
const step = () => doc.getElementById('gStep').textContent;

setTimeout(() => {
  const panel = doc.getElementById('guidePanel');
  ok(!!panel, 'панель мастера есть в разметке');
  ok(!panel.classList.contains('on'), 'мастер закрыт при первом запуске');

  click(doc.getElementById('btnGuide'));
  ok(panel.classList.contains('on'), 'кнопка «Мастер» открывает панель');
  ok(step() === 'Шаг 1 из 27', 'первый шаг — центр карты', step());
  ok(doc.getElementById('gTitle').textContent.includes('Нижний Новгород'), 'заголовок карты «Нижний Новгород»');
  ok(doc.querySelector('.g-pic img, .g-pic svg'), 'на карточке шага есть картинка');
  const coatImg = doc.querySelector('.g-pic img');
  ok(!!coatImg && /^data:image\/png;base64,/.test(coatImg.getAttribute('src')), 'на шаге центра — присланный герб', coatImg && coatImg.getAttribute('alt'));

  // 1. создаём карту
  click(act());
  ok(nodesText().includes('Нижний Новгород'), 'центр карты создан', nodesText().join(' | '));
  ok(step() === 'Шаг 2 из 27', 'после создания шаг сменился', step());

  // 1б. герб виден на самой карте
  const rootNode = [...doc.querySelectorAll('#nodes .node')].find(n => n.textContent.includes('Нижний Новгород'));
  ok(!!rootNode.querySelector('.n-pic img'), 'герб виден на самой карте, в центре');

  // 2. ветка «История»
  ok(doc.querySelector('.g-card h3').textContent === 'История', 'шаг 2 — ветка «История»');
  click(act());
  ok(nodesText().includes('История'), 'ветка «История» появилась на карте');
  const histNode = [...doc.querySelectorAll('#nodes .node')].find(n => n.textContent.trim() === 'История');
  ok(!!histNode && !!histNode.querySelector('.n-pic svg'), 'у ветки на карте есть рисунок');

  // 3. первый пункт истории
  const h3 = doc.querySelector('.g-card h3').textContent;
  ok(h3 === 'Основан в 1221 году', 'шаг 3 — год основания', h3);
  ok(doc.querySelector('.g-info').textContent.length > 40, 'у карточки есть пояснение');
  click(act());
  ok(nodesText().includes('Основан в 1221 году'), 'мысль добавлена в карту');

  // 3б. карточка герба в «Истории» — с картинкой на узле
  click(doc.getElementById('gNext'));                       // шаг «Герб Нижнего Новгорода»
  ok(doc.querySelector('.g-card h3').textContent === 'Герб Нижнего Новгорода', 'есть отдельная карточка герба', doc.querySelector('.g-card h3').textContent);
  click(act());
  const coatNode = [...doc.querySelectorAll('#nodes .node')].find(n => n.textContent.includes('Герб Нижнего Новгорода'));
  ok(!!coatNode && !!coatNode.querySelector('.n-pic img'), 'картинка герба появилась на узле карты');

  // 4. повторное добавление не дублирует
  const before = doc.querySelectorAll('#nodes .node').length;
  click(doc.getElementById('gPrev'));
  const prevAct = act();
  ok(prevAct.disabled, 'уже добавленный шаг нельзя добавить дважды');
  ok(doc.querySelectorAll('#nodes .node').length === before, 'дубликатов нет');
  click(doc.getElementById('gNext'));

  // 5. «Дальше» без добавления = пропуск
  const s5 = doc.querySelector('.g-card h3').textContent;
  click(doc.getElementById('gNext'));
  ok(doc.querySelector('.g-card h3').textContent !== s5, '«Дальше» пролистывает шаг');

  // 6. прогресс и счётчик
  ok(/Обязательных: 2 из 19/.test(doc.getElementById('gDone').textContent), 'счётчик обязательных', doc.getElementById('gDone').textContent);
  ok(doc.querySelectorAll('.g-chip').length === 4, 'четыре ветки в списке', doc.querySelectorAll('.g-chip').length);
  ok(doc.querySelector('.g-chip b').textContent === '2/4', 'у «Истории» 2 из 4', doc.querySelector('.g-chip b').textContent);

  // 7. прыжок по чипу ветки
  const chips = doc.querySelectorAll('.g-chip');
  click(chips[2]);
  ok(doc.querySelector('.g-card h3').textContent === 'Известные люди', 'чип ветки переключает шаг', doc.querySelector('.g-card h3').textContent);

  // 7б. «не больше пяти»: в ветке 5 обязательных и подсказка про остальное
  click(chips[1]);                                  // «Ремёсла»
  for (let i = 0; i < 6; i++) click(doc.getElementById('gNext'));   // ветка + 5 карточек
  const hintTitle = doc.querySelector('.g-card h3').textContent;
  ok(/^Ещё/.test(hintTitle), 'после пяти карточек — подсказка «по желанию»', hintTitle);
  ok(/не нужно/.test(doc.querySelector('.g-info').textContent), 'в подсказке сказано, что это не обязательно');
  ok(doc.querySelector('.g-kicker').textContent.includes('по желанию'), 'подсказка помечена «по желанию»');
  click(act());                                     // раскрываем
  const extraName = doc.querySelector('.g-card h3').textContent;
  ok(doc.querySelector('.g-kicker').textContent.startsWith('по желанию'), 'лишняя карточка помечена', doc.querySelector('.g-kicker').textContent);
  ok(act().textContent === 'Добавить по желанию', 'кнопка не требует добавлять', act().textContent);
  click(act());
  ok(nodesText().includes(extraName), 'необязательную карточку тоже можно добавить', extraName);
  ok(/по желанию \+1/.test(doc.getElementById('gDone').textContent), 'счётчик показывает добавленное сверх плана', doc.getElementById('gDone').textContent);
  ok(/Обязательных: 2 из 19/.test(doc.getElementById('gDone').textContent), 'обязательная цель не выросла', doc.getElementById('gDone').textContent);

  // 7в. у каждого места — своя узнаваемая картинка
  const sights = window.__mk.NN_SIGHTS;
  ok(sights.every(s => !!s.pic), 'у каждого места есть картинка', sights.filter(s => !s.pic).map(s => s.n).join());
  ok(new Set(sights.map(s => s.pic)).size === 27, 'все 27 картинок разные', new Set(sights.map(s => s.pic)).size);

  // 8. вторая карта — достопримечательности
  click([...doc.querySelectorAll('.g-tab')][1]);
  ok(doc.getElementById('gTitle').textContent.includes('Достопримечательности'), 'вкладка «Достопримечательности»');
  ok(step() === 'Шаг 1 из 17', 'у второй карты свой набор шагов', step());
  ok(doc.querySelector('.g-pic svg').getAttribute('viewBox') === '0 0 40 40', 'на карточке места — рисунок места, а не значок');
  click(act());                          // автозамена карты (старая — в библиотеку)
  ok(nodesText().includes('Достопримечательности Нижнего Новгорода'), 'создана карта мест', nodesText().join(' | ').slice(0, 120));
  const lib = JSON.parse(window.localStorage.getItem('mindmap-lib-v1') || '{"maps":[]}');
  ok(lib.maps.some(m => /Нижний Новгород.*до мастера/.test(m.name)), 'прежняя карта сохранена в «Мои карты»', lib.maps.map(m=>m.name).join(' | '));

  // 9. ветка-зона и место в ней
  click(act());   // ветка «Вокруг Кремля»
  ok(nodesText().includes('Вокруг Кремля'), 'ветка-зона добавлена');
  const place = doc.querySelector('.g-card h3').textContent;
  click(act());
  ok(nodesText().includes(place), 'место добавлено в ветку', place);
  const zoneNode = [...doc.querySelectorAll('#nodes .node')].find(n => n.textContent.trim() === 'Вокруг Кремля');
  ok(!!zoneNode && !!zoneNode.querySelector('.n-pic svg'), 'у ветки-зоны на карте есть рисунок');
  const placeNode = [...doc.querySelectorAll('#nodes .node')].find(n => n.textContent.trim() === place);
  const placeSvg = placeNode && placeNode.querySelector('.n-pic svg');
  ok(!!placeSvg && placeSvg.getAttribute('viewBox') === '0 0 40 40', 'рисунок места виден на узле карты', place);
  ok(!!placeNode.classList.contains('with-pic'), 'узел с рисунком размечен под картинку');

  // 10. закрытие
  click(doc.getElementById('gClose'));
  ok(!panel.classList.contains('on'), 'панель закрывается');
  ok(!doc.getElementById('backdrop').classList.contains('on'), 'затемнение снято');

  console.log(fails ? `\n${fails} проверка(и) не прошли` : '\nвсе проверки прошли');
  process.exit(fails ? 1 : 0);
}, 80);
