// /systems/ (rows PF5 and PF10): what this site adds to the hook of the toolkit's board. tools/switchboard.py puts board_files.js of the
// pin before it and the board after it, in one file. Before it runs the page is complete: a dressed grid, and each switch a link to a page.
(() => {
  const page = document.documentElement, ways = document.getElementById('ways'), under = document.getElementById('under');
  const { fronts } = JSON.parse(document.getElementById('fronts').textContent), asked = page.dataset.wait, name = document.getElementById('of');
  let first = asked && page.dataset.theme;   // the mode of the look that the address asked for: the head of the page read it
  const dressed = document.querySelector('#themes [aria-current]').dataset.value;
  let on = dressed;
  // the marker of the switches stands on the look that was asked for from the first moment: it does not slide there
  const ready = () => {
    if (!('wait' in page.dataset)) return;
    page.dataset.placed = '';
    page.removeAttribute('data-wait');
    requestAnimationFrame(() => requestAnimationFrame(() => page.removeAttribute('data-placed')));
  };
  Object.assign(globalThis.switchboard, {
    // the frame has the mode of the look, and the way to the app is that of the look
    shown({ theme, mode }) {
      // the board shows the look of the page while the one that was asked for is on its way: nobody sees it
      if ('wait' in page.dataset && theme === dressed) return;
      page.dataset.theme = mode;
      if (theme !== on) {
        on = theme;
        // attributes alone: a new node here makes the browser work out the styles of the whole page again
        [...ways.children].forEach((item, i) => { const to = fronts[theme].ways[i]; item.hidden = !to; if (to) item.firstElementChild.href = to; });
        ways.ariaLabel = fronts[theme].app;
        // an app with no public address (rcl) has its case alone: its name stays. A playground system has neither
        name.firstChild.data = fronts[theme].ways.some(Boolean) ? fronts[theme].name : '\u00a0';
      }
      if (theme !== asked) return ready();
      // with a part in the address the board keeps the mode of the look that the page came with
      if (first && first !== mode) queueMicrotask(() => { document.getElementById('mode').click(); ready(); }); else ready();
      first = null;
    },
    // the board says it
    failed() { ready(); page.dataset.theme = page.dataset.mode; },
  });
  // the page comes complete: what a look fades in when it comes does not fade in with the page (grid.css)
  addEventListener('load', () => requestAnimationFrame(() => requestAnimationFrame(() => document.getElementById('grid').removeAttribute('data-first'))), { once: true });
  // the board dresses the instruments under the fold a moment after the load, and the browser then paints parts of the tiles above again, a shade off:
  // the group is not painted until a person does something, or until it is in view. Its place is kept, and its heading is there from the start
  const played = document.getElementById('played');
  if (played && played.getBoundingClientRect().top > innerHeight) {
    const types = ['scroll', 'wheel', 'pointermove', 'pointerdown', 'keydown', 'focusin'], how = { capture: true, passive: true };
    const free = () => { played.removeAttribute('data-held'); seen.disconnect(); for (const type of types) removeEventListener(type, free, how); };
    const seen = new IntersectionObserver(list => { if (list.at(-1).isIntersecting) free(); });
    played.dataset.held = '';
    seen.observe(played);
    for (const type of types) addEventListener(type, free, how);
  }
  // a digit that plays a field of the handpan is not the key of a look too
  document.querySelector('main').addEventListener('keydown', e => { if (e.defaultPrevented && /^\d$/.test(e.key)) e.stopPropagation(); });
  // the screens load when the strip is in view, and from the first scroll on when it comes near
  const nearer = rootMargin => new IntersectionObserver((seen, self) => {
    for (const { isIntersecting, target } of seen) if (isIntersecting) { self.unobserve(target); target.innerHTML = target.querySelector('noscript').textContent.replaceAll(' loading="lazy"', ''); }
  }, { rootMargin });
  let near = nearer('0px');
  const watch = () => { near.disconnect(); const strip = under.querySelector('.screens'); if (strip?.querySelector('noscript')) near.observe(strip); };
  // what is under the grid has another height in each look: a reader who is at the foundations stays there
  const place = () => document.getElementById('foundations').getBoundingClientRect().top;
  let was = Infinity;
  addEventListener('scroll', () => { was = page.dataset.compare ? Infinity : place(); }, { passive: true });
  new MutationObserver(() => { if (was < innerHeight * .75) scrollBy({ top: place() - was, behavior: 'instant' }); watch(); }).observe(under, { childList: true });
  watch();
  addEventListener('scroll', () => { near.disconnect(); near = nearer('600px'); watch(); }, { once: true, passive: true });
})();
