/* Escala Web — shared behaviour: language, menu, reveals, copy buttons, floating WhatsApp. */
(function(){
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
const $ = (s, r=document) => r.querySelector(s);
const $$ = (s, r=document) => [...r.querySelectorAll(s)];

/* ── language ── */
let current = 'es';
function applyLang(l){
  current = l;
  document.documentElement.lang = l;
  $$('[data-i18n]').forEach(el => { const v = T[l][el.dataset.i18n]; if (v) el.textContent = v; });
  $$('[data-i18n-label]').forEach(el => { const v = T[l][el.dataset.i18nLabel]; if (v) el.setAttribute('aria-label', v); });
  $$('[data-lang-block]').forEach(el => { el.hidden = el.dataset.langBlock !== l; });
  $$('.lang button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lang === l)));
  const tk = document.body.dataset.title; if (tk && T[l][tk]) document.title = T[l][tk];
  syncMenuLabel();
  try { localStorage.setItem('lang', l); } catch (e) {}
}
/* language switch: the text on screen turns to dust and the dust re-forms the new language (assets/dust.js) */
let switching = false;
function onScreen(el){
  const r = el.getBoundingClientRect();
  return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight && !el.closest('.menu-panel');
}
function setLang(l){
  if (!T[l] || l === current || switching) return;
  const D = window.Dust;
  if (!D || !document.body.animate) { applyLang(l); return; }
  switching = true;
  const vis = $$('[data-i18n]').filter(onScreen);
  const blocks = $$('[data-lang-block]:not([hidden])').filter(onScreen);
  blocks.forEach(b => b.animate([{opacity:1},{opacity:0}], {duration:300, fill:'forwards'}));
  const swap = () => {
    applyLang(l);
    $$('[data-lang-block]').forEach(b => b.getAnimations().forEach(a => a.cancel()));
    $$('[data-lang-block]:not([hidden])').forEach(b => b.animate([{opacity:0},{opacity:1}], {duration:600, easing:'ease-out'}));
  };
  (reduceMotion.matches ? D.fade(vis, swap) : D.snap(vis, swap))
    .catch(() => applyLang(l))
    .finally(() => { switching = false; });
}
$$('.lang button').forEach(b => b.addEventListener('click', () => setLang(b.dataset.lang)));

/* ── mobile menu ── */
const header = $('header.site'), menuBtn = $('#menu-btn'), panel = $('#menu-panel');
function syncMenuLabel(){
  if (!menuBtn) return;
  const open = menuBtn.getAttribute('aria-expanded') === 'true';
  menuBtn.setAttribute('aria-label', T[current][open ? 'menuClose' : 'menuOpen']);
}
function setMenu(open, focusBack){
  if (!menuBtn) return;
  menuBtn.setAttribute('aria-expanded', String(open));
  panel.toggleAttribute('data-open', open);
  header.toggleAttribute('data-menu-open', open);
  $$('a', panel).forEach(a => a.tabIndex = open ? 0 : -1);
  syncMenuLabel();
  if (open) { const first = $('a', panel); if (first) first.focus({preventScroll:true}); }
  else if (focusBack) menuBtn.focus();
}
if (menuBtn){
  setMenu(false);
  menuBtn.addEventListener('click', () => setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'));
  addEventListener('keydown', e => { if (e.key === 'Escape' && panel.hasAttribute('data-open')) setMenu(false, true); });
  document.addEventListener('click', e => { if (panel.hasAttribute('data-open') && !header.contains(e.target)) setMenu(false); });
  matchMedia('(min-width: 821px)').addEventListener('change', e => { if (e.matches) setMenu(false); });
}

/* ── header hairline once the page scrolls ── */
const onScroll = () => header && header.toggleAttribute('data-scrolled', scrollY > 8);
addEventListener('scroll', onScroll, {passive:true}); onScroll();


/* ── copy buttons: icon morph + label swap ── */
$$('.copy').forEach(b => {
  let t;
  b.addEventListener('click', () => {
    const label = $('.copy-txt', b);
    const done = () => { b.dataset.state = 'copied'; label.textContent = T[current].copied; clearTimeout(t); t = setTimeout(() => { delete b.dataset.state; label.textContent = T[current].copy; }, 1800); };
    const fallback = () => { const v = $('.val', b.parentElement); const r = document.createRange(); r.selectNodeContents(v); const s = getSelection(); s.removeAllRanges(); s.addRange(r); };
    try { navigator.clipboard.writeText(b.dataset.copy).then(done, fallback); } catch (e) { fallback(); }
  });
});

/* ── reveals: what enters together cascades in reading order ── */
const rvTargets = $$('[data-rv]');
if ('IntersectionObserver' in window){
  const rv = new IntersectionObserver(es => {
    let n = 0;
    es.filter(e => e.isIntersecting)
      .sort((a,b) => a.boundingClientRect.top - b.boundingClientRect.top || a.boundingClientRect.left - b.boundingClientRect.left)
      .forEach(e => { e.target.style.setProperty('--d', Math.min(n++ * 90, 450) + 'ms'); e.target.classList.add('in'); rv.unobserve(e.target); });
  }, {threshold:0.15});
  rvTargets.forEach(el => rv.observe(el));
} else rvTargets.forEach(el => el.classList.add('in'));


/* ── start ── */
let saved = null; try { saved = localStorage.getItem('lang'); } catch (e) {}
applyLang(T[saved] ? saved : 'es');
})();
