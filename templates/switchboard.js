// /systems/ (row PF5). tools/switchboard.py puts the toolkit's board, unchanged, in the place of the marked line and writes
// site/systems/board.js. The board wants every look at the start. This script gives it all looks but empty, and fills one
// when its switch is touched. Before it runs the page is complete: a dressed grid, and each switch a link to a page.
(() => {
const run = (JSON, document) => {
/* BOARD */
};
const page = document.documentElement, data = JSON.parse(document.getElementById('fronts').textContent);
const { fronts, bar, bare } = data, names = Object.keys(fronts), loads = {};
const asked = new URLSearchParams(location.search).get('theme'), first = names.includes(asked) ? asked : names[0];
const look = document.getElementById('look'), head = document.getElementById('ways'), grid = document.getElementById('grid').shadowRoot;
const template = html => { const t = document.createElement('template'); t.innerHTML = html; return t; };
const get = async (url, as) => { const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`); return r[as](); };
const linked = href => document.querySelector(`link[rel="stylesheet"][href="${href}"]`) ? null : new Promise((ok, no) => {
  document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href, onload: ok, onerror: no }));
});
let started = false, wanted = null, shown = names[0];

// one look: its style, its markup, its part of the page and its faces
const load = name => loads[name] ??= (async () => {
  const [css, { markup, page: bands, ways, app }] = await Promise.all([get(`${name}/look.css`, 'text'), get(`${name}/look.json`, 'json'), linked(`${name}/page.css`)]);
  const faces = [...document.fonts].filter(f => f.family.replace(/["']/g, '').startsWith(`${name}/`));
  await Promise.race([Promise.allSettled(faces.map(f => f.load())), new Promise(r => setTimeout(r, 600))]);
  const front = fronts[name];
  Object.assign(front, { css, bands, ways, app, ready: true });
  for (const part in markup) front.markup[part] = started ? template(markup[part]) : markup[part];
  if (started) front.sheet.replaceSync(css);
})().catch(e => { delete loads[name]; throw e; });

const themes = () => document.getElementById('themes');
const item = name => themes().querySelector(`[value="${name}"]`);
const failed = new Set();
/** Show a look that is not here yet: when it is, its switch is pressed. The last one asked for wins. A look that does not
    come leaves the board as it is; asked for a second time, its own page opens. */
const want = name => {
  wanted = name;
  for (const s of themes().children) if (s.value === name) s.setAttribute('aria-busy', true); else s.removeAttribute('aria-busy');
  load(name).then(() => { if (wanted === name) { settle(); item(name).click(); } }, () => {
    if (wanted !== name) return;
    settle();
    if (failed.has(name)) location.href = `${name}/`; else failed.add(name);
  });
};
const settle = () => { wanted = null; for (const s of themes().children) s.removeAttribute('aria-busy'); };
const missing = name => fronts[name] && !fronts[name].ready;

// the screens load when the strip comes into view
const near = new IntersectionObserver(seen => {
  for (const { isIntersecting, target } of seen) if (isIntersecting) { near.unobserve(target); target.innerHTML = target.querySelector('noscript').textContent; }
});
const watch = () => { const strip = look.querySelector('.screens'); if (strip?.querySelector('noscript')) near.observe(strip); };
const follow = () => {
  const now = themes().querySelector('[aria-checked="true"]')?.value;
  if (now && now !== shown) { shown = now; near.disconnect(); look.innerHTML = fronts[now].bands; head.innerHTML = fronts[now].ways; head.ariaLabel = fronts[now].app; watch(); }
};

function start() {
  document.getElementById('bar').innerHTML = bar;
  for (const cell of grid.querySelectorAll('[data-cell]')) cell.innerHTML = bare[cell.dataset.cell];
  grid.querySelector('link[data-look]').remove();
  started = true;
  // the board loads every face of the document at its start; here a look's faces come with the look
  Object.defineProperty(document, 'fonts', { value: [], configurable: true });
  try { run({ parse: () => ({ lib: '', frame: '', fronts }) }, document); } finally { delete document.fonts; }
  const mode = () => { page.dataset.theme = page.dataset.mode; };
  mode();
  follow();
  new MutationObserver(mode).observe(page, { attributeFilter: ['data-mode'] });
  new MutationObserver(follow).observe(themes(), { subtree: true, attributeFilter: ['aria-checked'] });
  page.removeAttribute('data-wait');
  for (const type of ['pointerover', 'pointerdown', 'focusin']) themes().addEventListener(type, e => { const s = e.target.closest('.switch'); if (s) load(s.value).catch(() => {}); });
}

// the three ways to a look, each before the board hears of it: a switch, a digit, and the button in the sheet
document.addEventListener('partchange', e => {
  if (e.target !== themes()) return;
  if (missing(e.detail.value)) { e.preventDefault(); e.stopImmediatePropagation(); want(e.detail.value); } else settle();
}, true);
document.addEventListener('keydown', e => {
  const name = names[e.key - 1];
  if (!started || !name || e.ctrlKey || e.metaKey || e.altKey || e.composedPath()[0].matches?.('input:not([type="range"]), textarea, select, [contenteditable]')) return;
  if (!missing(name)) return settle();
  e.stopImmediatePropagation();
  want(name);
}, true);
document.addEventListener('click', e => {
  // the look that is on sends no change: a press on it still takes back what was asked for before
  if (started && e.target.closest?.('#themes .switch')?.value === shown) return settle();
  const name = started && e.composedPath()[0].closest?.('[data-el="next"]') && names[(names.indexOf(shown) + 1) % names.length];
  if (name && missing(name)) { e.stopImmediatePropagation(); want(name); }
}, true);

watch();
load(first).then(start).catch(e => { page.removeAttribute('data-wait'); console.warn(e); });
})();
