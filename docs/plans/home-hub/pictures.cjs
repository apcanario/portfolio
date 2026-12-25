// The pictures of the overview: node docs/plans/home-hub/pictures.cjs, after draw.py. Today's home comes from site/ (python3 tools/build.py).
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const here = __dirname, today = path.join(here, '../../../site/index.html'), tmp = path.join(require('os').tmpdir(), 'home-hub');
const cut = (n, k, w, t) => path.join(tmp, `${n}-${k}-${w}-${t}.png`);
(async () => {
  fs.mkdirSync(tmp, { recursive: true });
  const b = await chromium.launch({ executablePath: process.env.VERIFY_CHROMIUM }), jobs = [['today', 'home', 390, 'light']];
  for (const n of [1, 2, 3]) for (const k of ['home', 'work']) for (const [w, t] of [[390, 'light'], [1440, 'light'], [1440, 'dark'], [390, 'dark']]) jobs.push([n, k, w, t]);
  const take = async ([n, k, w, t]) => {
    const p = await b.newPage({ viewport: { width: w, height: w < 800 ? 844 : 900 }, colorScheme: t, deviceScaleFactor: w < 800 ? 2 : 1 });
    await p.goto('file://' + (n === 'today' ? today : path.join(here, `${n}-${k}.html`)));
    await p.addStyleTag({ content: '.drawbar{display:none!important}' });
    await p.evaluate(() => { document.querySelectorAll('img').forEach(i => { i.loading = 'eager'; }); return document.fonts.ready; });
    await p.waitForTimeout(300); await p.screenshot({ path: cut(n, k, w, t), fullPage: true }); await p.close();
  };
  let i = 0; await Promise.all([0, 1, 2, 3].map(async () => { while (i < jobs.length) await take(jobs[i++]); }));
  const compose = async (name, width, html, scale = 1) => {
    const f = path.join(tmp, 'c.html');
    fs.writeFileSync(f, `<body style="margin:0;padding:20px;background:#131316;color:#f2f2f2;font:700 17px/1.4 monospace;width:${width - 40}px"><style>.r{display:flex;gap:20px;align-items:flex-start}.r>div{flex:1;min-width:0}img{width:100%;display:block;margin-top:8px}</style>${html}`);
    const p = await b.newPage({ viewport: { width, height: 400 }, deviceScaleFactor: scale });
    await p.goto('file://' + f, { waitUntil: 'load' }); await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(here, 'pictures', name), type: 'jpeg', quality: 74, fullPage: true }); await p.close();
  };
  const col = (label, ...f) => `<div>${label}${f.map(x => `<img src="${x}">`).join('')}</div>`, N = { 1: '1 Rooms', 2: '2 Numbers', 3: '3 Cover' };
  await compose('lengths.jpg', 1240, `<div class="r">${col('Today', cut('today', 'home', 390, 'light'))}${[1, 2, 3].map(n => col(N[n], cut(n, 'home', 390, 'light'))).join('')}</div>`);
  await compose('three.jpg', 1440, `<div class="r">${[1, 2, 3].map(n => col(N[n], cut(n, 'home', 1440, 'light'))).join('')}</div><br><div class="r">${[1, 2, 3].map(n => col('', cut(n, 'home', 390, 'light'))).join('')}</div>`);
  for (const n of [1, 2, 3]) {
    await compose(`${n}-phone.jpg`, 860, `<div class="r">${col('Home', cut(n, 'home', 390, 'light'))}${col('All projects', cut(n, 'work', 390, 'light'))}</div>`);
    await compose(`${n}-wide.jpg`, 1100, `<div class="r">${col('Home', cut(n, 'home', 1440, 'light'))}${col('All projects', cut(n, 'work', 1440, 'dark'))}</div>`);
  }
  await b.close();
})();
