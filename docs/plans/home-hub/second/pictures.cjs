// The pictures of the second round, taken from the built home: python3 tools/build.py, then node docs/plans/home-hub/second/pictures.cjs
// The two states that are not built are made here, in the page: the other order, and the home with a third hero.
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), os = require('os');
const site = path.join(__dirname, '../../../../site'), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'hub-'));
const states = {
  built: () => {},
  other: () => { document.querySelector('#projects').after(document.querySelector('#process')); },
  three: line => {
    const all = document.querySelector('#projects'), s = all.cloneNode(true), a = document.querySelector('#p-academy');
    s.id = 'suite-hero'; s.querySelectorAll('.old').forEach(x => x.remove());
    s.querySelector('h3').textContent = 'Creative Suite';
    const p = document.createElement('p'); p.className = 'line'; p.textContent = line; s.querySelector('.chap-b').append(p);
    a.parentNode.insertBefore(s, a); all.querySelector('.num').remove();
  },
};
(async () => {
  const b = await chromium.launch({ executablePath: process.env.VERIFY_CHROMIUM }), h = {};
  await Promise.all(Object.keys(states).flatMap(k => [360, 1280].map(async w => {
    const p = await b.newPage({ viewport: { width: w, height: 800 }, deviceScaleFactor: w < 700 ? 2 : 1, colorScheme: 'light' });
    await p.goto('file://' + path.join(site, 'work/index.html'));
    const line = await p.evaluate(() => document.querySelector('#suite .group-text p').textContent.split('. ')[0] + '.');
    await p.goto('file://' + path.join(site, 'index.html')); await p.evaluate(states[k], line);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    h[k + w] = await p.evaluate(() => document.documentElement.scrollHeight);
    await p.screenshot({ path: path.join(tmp, `${k}-${w}.png`), fullPage: true }); await p.close();
  })));
  const board = async (name, width, cols) => {
    const f = path.join(tmp, name + '.html');
    fs.writeFileSync(f, `<body style="margin:0;padding:20px;background:#131316;color:#f2f2f2;font:700 17px/1.4 monospace;width:${width - 40}px"><style>div{display:flex;gap:20px;align-items:flex-start}figure{flex:1;min-width:0;margin:0}img{width:100%;display:block;margin-top:8px}</style><div>`
      + cols.map(([t, k, w]) => `<figure>${t}<br>${h[k + w]} px<img src="${k}-${w}.png"></figure>`).join('') + '</div>');
    const p = await b.newPage({ viewport: { width, height: 300 } }); await p.goto('file://' + f); await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(__dirname, name + '.jpg'), type: 'jpeg', quality: 78, fullPage: true }); await p.close();
  };
  for (const [n, w, width] of [['phone', 360, 820], ['laptop', 1280, 1400]]) {
    await board(`order-${n}`, width, [['Process first (built)', 'built', w], ['Projects first', 'other', w]]);
    await board(`heroes-${n}`, width, [['Two heroes (built)', 'built', w], ['Three, later', 'three', w]]);
  }
  console.log(h); await b.close();
})();
