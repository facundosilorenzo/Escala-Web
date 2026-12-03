/* Escala Web — Google Ads tag with cookie consent (RGPD / LSSI, AEPD guide).
   Nothing from Google loads until the visitor presses "Aceptar".
   Until TAG_ID is set this file does nothing at all: no banner, no requests. */
(function(){
/* ── settings: paste the values from Google Ads here ── */
var TAG_ID = 'GTM-KQNTLN8R';  // Google tag of the Google Ads account (from its install screen)
var SEND_TO = 'AW-18610847158/ZnAoCIqcocQdELb7q6pF';             // conversion "Contacto": the send_to value 'AW-123456789/AbCdEf...' from its event snippet
var STORE = 'cookie-consent';          // 'granted' | 'denied', remembered for 6 months
var MAX_AGE = 1000 * 60 * 60 * 24 * 182;

if (!/^(GTM|GT|AW|G)-[A-Z0-9]+$/.test(TAG_ID)) return;
var HAS_CONVERSION = /^AW-\d+\/[\w-]+$/.test(SEND_TO);

var TXT = {
  es: { msg: 'Uso cookies de Google Ads solo para saber si mis anuncios funcionan, contando cuántas personas me escriben desde la web. Puedes aceptarlas o rechazarlas.', ok: 'Aceptar', no: 'Rechazar', more: 'Más información', label: 'Aviso de cookies', link: 'Cookies' },
  en: { msg: 'I use Google Ads cookies only to know whether my ads work, by counting how many people contact me from this website. You can accept or reject them.', ok: 'Accept', no: 'Reject', more: 'More information', label: 'Cookie notice', link: 'Cookies' },
  it: { msg: 'Uso i cookie di Google Ads solo per sapere se i miei annunci funzionano, contando quante persone mi scrivono dal sito. Puoi accettarli o rifiutarli.', ok: 'Accetta', no: 'Rifiuta', more: 'Più informazioni', label: 'Avviso sui cookie', link: 'Cookie' }
};
function lang(){ var l = document.documentElement.lang; return TXT[l] ? l : 'es'; }

/* ── Google tag, Consent Mode v2: everything denied by default ── */
window.dataLayer = window.dataLayer || [];
function gtag(){ dataLayer.push(arguments); }
window.gtag = window.gtag || gtag;
gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied' });

var loaded = false;
function loadTag(){
  if (loaded) return; loaded = true;
  gtag('consent', 'update', { ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'denied', analytics_storage: 'denied' });
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/' + (/^GTM-/.test(TAG_ID) ? 'gtm.js' : 'gtag/js') + '?id=' + TAG_ID;
  document.head.appendChild(s);
  gtag('js', new Date());
  if (!/^GTM-/.test(TAG_ID)) gtag('config', TAG_ID);
  if (HAS_CONVERSION) gtag('config', SEND_TO.split('/')[0]);
}

function read(){
  try {
    var v = JSON.parse(localStorage.getItem(STORE));
    if (v && (v.c === 'granted' || v.c === 'denied') && Date.now() - v.t < MAX_AGE) return v.c;
  } catch (e) {}
  return null;
}
function save(c){ try { localStorage.setItem(STORE, JSON.stringify({ c: c, t: Date.now() })); } catch (e) {} }

/* ── conversions: a click on WhatsApp, phone or email = a contact ── */
document.addEventListener('click', function(e){
  var a = e.target.closest && e.target.closest('a[href]');
  if (!a || !loaded || !HAS_CONVERSION) return;
  var h = a.getAttribute('href');
  var kind = /wa\.me|whatsapp/.test(h) ? 'whatsapp' : /^tel:/.test(h) ? 'telefono' : /^mailto:/.test(h) ? 'email' : null;
  if (!kind) return;
  gtag('event', 'conversion', { send_to: SEND_TO, value: 1.0, currency: 'EUR', event_label: kind });
}, true);

/* ── banner ── */
var css = '' +
'.ck{position:fixed;z-index:120;left:max(16px,env(safe-area-inset-left,0px));right:max(16px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));max-width:440px;padding:20px;border:1px solid #2E2E33;border-radius:16px;background:#141416;color:#EEEAE1;font:400 15px/1.5 Archivo,system-ui,-apple-system,"Segoe UI",sans-serif;box-shadow:0 2px 4px rgb(0 0 0 / .3),0 24px 48px -16px rgb(0 0 0 / .7);transform:translateY(calc(100% + 24px));opacity:0;transition:transform 420ms cubic-bezier(0.23,1,0.32,1),opacity 300ms ease}' +
'.ck.in{transform:none;opacity:1}' +
'.ck p{margin:0 0 4px;text-wrap:pretty}' +
'.ck .ck-more{color:#93A6FF;text-decoration:underline;text-underline-offset:3px;font-size:14px}' +
'.ck .ck-row{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:16px}' +
'.ck button{height:44px;border-radius:999px;font:600 15px/1 Archivo,system-ui,sans-serif;cursor:pointer;transition:background 200ms ease,transform 160ms cubic-bezier(0.23,1,0.32,1)}' +
'.ck button:active{transform:scale(.97)}' +
'.ck button:focus-visible{outline:2px solid #93A6FF;outline-offset:2px}' +
'.ck .ck-no{border:1px solid rgb(238 234 225 / .35);background:transparent;color:#EEEAE1}' +
'.ck .ck-ok{border:1px solid #EEEAE1;background:#EEEAE1;color:#050505}' +
'@media (hover:hover) and (pointer:fine){.ck .ck-no:hover{background:rgb(238 234 225 / .08)}.ck .ck-ok:hover{background:#fff}}' +
'@media (prefers-reduced-motion:reduce){.ck{transition:opacity 200ms ease;transform:none}}' +
'.ck-open{background:none;border:0;padding:0;color:inherit;font:inherit;cursor:pointer;min-height:32px}' +
'.foot-legal .ck-open{color:#9A968D;text-decoration:underline;text-underline-offset:0.2em;text-decoration-thickness:1px}' +
'@media (hover:hover){.ck-open:hover{color:#EEEAE1}}';

var box = null;
function texts(){
  if (!box) return;
  var t = TXT[lang()];
  box.setAttribute('aria-label', t.label);
  box.querySelector('p').textContent = t.msg;
  var m = box.querySelector('.ck-more'); m.textContent = t.more; m.href = '/privacidad.html#cookies' + (lang() === 'es' ? '' : '-' + lang());
  box.querySelector('.ck-ok').textContent = t.ok;
  box.querySelector('.ck-no').textContent = t.no;
}
function show(){
  if (box) return;
  box = document.createElement('section');
  box.className = 'ck';
  box.setAttribute('role', 'region');
  box.innerHTML = '<p></p><a class="ck-more" href="/privacidad.html#cookies"></a><div class="ck-row"><button type="button" class="ck-no"></button><button type="button" class="ck-ok"></button></div>';
  texts();
  box.querySelector('.ck-ok').onclick = function(){ save('granted'); loadTag(); hide(); };
  box.querySelector('.ck-no').onclick = function(){
    save('denied'); hide();
    if (loaded) location.reload(); // tag already running: reload so it stops
  };
  document.body.appendChild(box);
  requestAnimationFrame(function(){ requestAnimationFrame(function(){ box.classList.add('in'); }); });
}
function hide(){
  var b = box; box = null; if (!b) return;
  b.classList.remove('in');
  setTimeout(function(){ b.remove(); }, 450);
}

function start(){
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  /* footer link "Cookies" to change your mind */
  [].forEach.call(document.querySelectorAll('[data-cookie-settings]'), function(el){
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'ck-open'; b.textContent = TXT[lang()].link;
    b.onclick = show;
    el.replaceWith(b);
  });
  new MutationObserver(function(){
    texts();
    [].forEach.call(document.querySelectorAll('.ck-open'), function(b){ b.textContent = TXT[lang()].link; });
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });

  var c = read();
  if (c === 'granted') loadTag();
  else if (c === null) {
    /* on the home page, wait until the intro animation has finished */
    var html = document.documentElement;
    if (!html.classList.contains('loading')) setTimeout(show, 600);
    else {
      var mo = new MutationObserver(function(){
        if (!html.classList.contains('loading')) { mo.disconnect(); setTimeout(show, 600); }
      });
      mo.observe(html, { attributes: true, attributeFilter: ['class'] });
    }
  }
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
