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
  // the ornament of a look (--a-art, as the lines on the card of portfolio): the library asks one time for a grid what the look wants, so it is asked again when a change of look is on the screen
  let turned = 0;
  const adorn = () => { cancelAnimationFrame(turned); turned = requestAnimationFrame(() => { turned = requestAnimationFrame(() => globalThis.switchboardKit.$core.sync(document.getElementById('grid').shadowRoot)); }); };
  // the names of the parts are buttons from the start. What they open is in played.js, with the parts that the board puts in (.played): it comes when a person does something. A press before it is there is not lost
  const caps = [...document.querySelectorAll('#grid > .cap, .played > .played-cap')], early = '.name, .sound';
  for (const cap of caps) {
    const word = cap.firstChild, name = Object.assign(document.createElement('button'), { type: 'button', className: 'name', value: cap.slot, ariaLabel: `${word.data} in all looks` });
    word.replaceWith(name);
    name.append(word);
  }
  const places = [...document.querySelectorAll('.played')];
  let coming = null, here = false, focus = null, pressed = null;
  const reach = one => one?.matches('.sound') ? one : one && caps.find(cap => cap.slot === one.value)?.querySelector('.name');
  const press = e => { if (!here && e.target.closest(early)) pressed = e.target.closest(early); };
  addEventListener('click', press, true);
  /** Bring played.js, one time; one that does not come is asked for again with the next thing that a person does. */
  const play = () => { coming ??= new Promise((done, no) => { document.head.append(Object.assign(document.createElement('script'), { src: 'played.js', onload: done, onerror() { this.remove(); no(); } })); })
    .catch(() => { coming = null; page.removeAttribute('data-late'); }); };
  if (new URLSearchParams(location.search).has('part')) { page.dataset.late = ''; play(); }
  Object.assign(globalThis.switchboard, {
    // the first line of played.js, and its last: in one task, so nobody sees the names change hands
    comes() {
      focus = caps.some(cap => cap.contains(document.activeElement)) ? document.activeElement : null;
      for (const cap of caps) cap.firstChild.replaceWith(cap.firstChild.firstChild);
    },
    came() {
      here = true;
      removeEventListener('click', press, true);
      for (const place of places) place.removeAttribute('data-bare');
      page.removeAttribute('data-late');
      if (focus) reach(focus).focus({ preventScroll: true });
      if (pressed) reach(pressed).click();
    },
    // the frame has the mode of the look, and the way to the app is that of the look
    shown({ theme, mode }) {
      // the board shows the look of the page while the one that was asked for is on its way: nobody sees it
      if ('wait' in page.dataset && theme === dressed) return;
      page.dataset.theme = mode;
      if (theme !== on) {
        on = theme;
        adorn();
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
  // the page comes complete: what a look fades in when it comes does not fade in with the page (grid.css). SHOWN of tools/switchboard.py says why the tiles are visible for a moment
  addEventListener('load', () => requestAnimationFrame(() => requestAnimationFrame(() => {
    const grid = document.getElementById('grid'), tiles = grid.shadowRoot.querySelectorAll('[data-item]');
    for (const tile of tiles) tile.style.contentVisibility = 'visible';
    grid.getBoundingClientRect();
    grid.removeAttribute('data-first');
    for (const tile of tiles) tile.style.contentVisibility = '';
  })), { once: true });
  // the board dresses the parts that it puts in a moment after it is there, and the browser then paints parts of the tiles above again, a shade off:
  // their places are not painted, and played.js does not come, until a person does something, or until one is near. The places are kept (places() of tools/switchboard.py), and the names of the groups are there from the start
  if (places.length) {
    const types = ['scroll', 'wheel', 'pointermove', 'pointerdown', 'keydown', 'focusin'], how = { capture: true, passive: true };
    const free = () => { for (const place of places) place.removeAttribute('data-held'); play(); if (here) { near.disconnect(); for (const type of types) removeEventListener(type, free, how); } };
    const near = new IntersectionObserver(list => { if (list.some(one => one.isIntersecting)) free(); }, { rootMargin: '10% 0px' });   // at 1920 by 1080 px the first of them is just under the fold, and the first view does not pay for it. In a higher window (2560 by 1440) it is in view, so it comes
    for (const place of places) { place.dataset.held = ''; near.observe(place); }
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
