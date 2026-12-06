// Рисунки в узлах карты: новые узлы берут свой рисунок, старые карты — по названию.
// Запуск:  npm i jsdom && node tests/map_pictures.js
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');
const APP = path.join(__dirname, '..', 'mindmap-kids.html');
let fails = 0;
const ok = (c, name, extra = '') => {
  console.log((c ? '  ok   ' : '  FAIL ') + name + (extra ? ' — ' + extra : ''));
  if (!c) fails++;
};

// карта, собранная до появления рисунков: у узлов нет поля pic
const OLD = { root:'n1', task:null, seq:5, name:'Моя карта', libId:null, nodes:{
  n1:{ id:'n1', parent:null, text:'Нижний Новгород', color:'#334155', collapsed:false },
  n2:{ id:'n2', parent:'n1', text:'Вокруг Кремля', color:'#B42318', collapsed:false },
  n3:{ id:'n3', parent:'n2', text:'Чкаловская лестница', color:'#B42318', collapsed:false },
  n4:{ id:'n4', parent:'n2', text:'Просто мысль', color:'#B42318', collapsed:false },
}};

const dom = new JSDOM(fs.readFileSync(APP, 'utf8'), {
  runScripts:'dangerously', pretendToBeVisual:true, url:'http://localhost/mindmap-kids.html',
  beforeParse(w){ w.localStorage.setItem('mindmap-kid-v1', JSON.stringify(OLD)); },
});
const { window } = dom, doc = window.document;
const node = t => [...doc.querySelectorAll('#nodes .node')].find(n => n.textContent.trim() === t);

setTimeout(() => {
  ok(!!node('Нижний Новгород'), 'старая карта открылась');
  const root = node('Нижний Новгород');
  ok(!!root && !!root.querySelector('.n-pic img'), 'центру старой карты подставлен герб');

  const zone = node('Вокруг Кремля');
  ok(!!zone && !!zone.querySelector('.n-pic svg'), 'ветке-зоне подставлен рисунок зоны');

  const place = node('Чкаловская лестница');
  const svg = place && place.querySelector('.n-pic svg');
  ok(!!svg && svg.getAttribute('viewBox') === '0 0 40 40', 'месту подставлен его рисунок');

  const plain = node('Просто мысль');
  ok(!!plain && !plain.querySelector('.n-pic'), 'у обычной мысли рисунка нет');

  ok(!!place && place.classList.contains('with-pic'), 'узел с рисунком размечен классом with-pic');

  const pics = [...doc.querySelectorAll('#nodes .n-pic')];
  ok(pics.length === 3, 'рисунков ровно три — по числу узнанных узлов', pics.length);

  console.log(fails ? `\n${fails} проверка(и) не прошли` : '\nвсе проверки прошли');
  process.exit(fails ? 1 : 0);
}, 160);
