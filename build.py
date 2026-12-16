"""Generates the static Escala Web pages (shared header/footer) into the repo root."""
import sys, re, json, pathlib
OUT = pathlib.Path(sys.argv[1])
SITE = 'https://escalaweb.org'  # custom domain (see CNAME); pages live at the root
PAGES = []
# structured data for Google: site name + logo (shown next to search results and in the knowledge panel)
LD = {'@context': 'https://schema.org', '@graph': [
  {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'Escala Web', 'inLanguage': ['es', 'en', 'it'], 'publisher': {'@id': SITE + '/#org'}},
  {'@type': 'Organization', '@id': SITE + '/#org', 'name': 'Escala Web', 'url': SITE + '/', 'logo': SITE + '/assets/icons/icon-512.png',
   'image': SITE + '/og-image.png', 'founder': {'@type': 'Person', 'name': 'Facundo Di Lorenzo'},
   'areaServed': 'Málaga, España', 'telephone': '+34663625836', 'email': 'dilorenzo.facundo19@gmail.com'},
]}

IC = {
 'arrow': '<svg class="ico ico-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 'down': '<svg class="ico ico-down" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6"/></svg>',
 'back': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>',
 'chat': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l1.2-4A8 8 0 1 1 8 18.8z"/></svg>',
 'check': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
 'pin': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 's1': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="M3 9h18M7 13h6M7 16h4"/></svg>',
 's2': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M9 8h6M9 11.5h6"/><rect x="9" y="15" width="6" height="2.5" rx="1.25"/></svg>',
 's3': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>',
 's4': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 11a8 8 0 0 0-14.6-4.5L3.5 8.5M3.5 4v4.5H8M4 13a8 8 0 0 0 14.6 4.5l1.9-2M20.5 20v-4.5H16"/></svg>',
}
NAV = [('servicios.html','navServices','Servicios'),('sobre-mi.html','navAbout','Sobre mí'),('preguntas-frecuentes.html','navFaq','Preguntas'),('contacto.html','navContact','Contacto')]

def t(key, es, tag='span', cls='', extra=''):
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-i18n="{key}"{extra}>{es}</{tag}>'

def scalebar(draw=True, ticks=True):
    tk = '<div class="ticks"><span>0</span><span>1</span><span>2</span></div>' if ticks else ''
    unit = '<span class="unit">km</span>' if ticks else ''
    return f'<div class="scalebar{" draw" if draw else ""}" aria-hidden="true"><div><div class="sb"><i></i><i></i><i></i><i></i><i></i></div>{tk}</div>{unit}</div>'

def header(cur):
    links = ''.join(f'<a href="{h}" data-i18n="{k}"{" aria-current=\"page\"" if h==cur else ""}>{es}</a>' for h,k,es in NAV)
    mlinks = ''.join(f'<li><a href="{h}" style="--i:{i}"{" aria-current=\"page\"" if h==cur else ""}><span data-i18n="{k}">{es}</span>{IC["arrow"]}</a></li>' for i,(h,k,es) in enumerate(NAV))
    return f'''<a class="skip" href="#contenido" data-i18n="skip">Saltar al contenido</a>
<header class="site">
  <div class="wrap bar">
    <a class="name" href="index.html"{' aria-current="page"' if cur=='index.html' else ''}><svg class="logo" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#1B3FD0"/><g fill="#F3F0E8"><rect x="10" y="36" width="12" height="12" rx="2"/><rect x="26" y="26" width="12" height="22" rx="2"/><rect x="42" y="16" width="12" height="32" rx="2"/></g></svg>Escala Web</a>
    <nav class="main" aria-label="Principal">
      <div class="links">{links}</div>
      <div class="lang" role="group" aria-label="Idioma / Language / Lingua">
        <svg class="globe" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>
        <div class="lang-opts">
          <span class="lang-ind" aria-hidden="true"></span>
          <button type="button" data-lang="es" aria-pressed="true">ES</button>
          <button type="button" data-lang="en" aria-pressed="false">EN</button>
          <button type="button" data-lang="it" aria-pressed="false">IT</button>
        </div>
      </div>
      <button type="button" class="menu-btn" id="menu-btn" aria-expanded="false" aria-controls="menu-panel"><span class="burger" aria-hidden="true"><i></i><i></i></span><span data-i18n="menu">Menú</span></button>
    </nav>
  </div>
  <div class="menu-panel" id="menu-panel"><ul class="wrap">{mlinks}</ul></div>
</header>'''

def footer():
    links = ''.join(f'<a href="{h}" data-i18n="{k}">{es}</a>' for h,k,es in NAV)
    return f'''<footer class="site">
  <div class="wrap">
    <p class="foot-mark" aria-hidden="true" data-rv>Escala Web</p>
    <nav class="foot-nav" aria-label="Pie">{links}</nav>
    <div class="foot-row">
      <span>© 2026 Escala Web · Facundo Di Lorenzo · <span data-i18n="footer">Diseño web · Málaga</span></span>
      <span class="foot-legal"><a href="aviso-legal.html" data-i18n="legalNotice">Aviso legal</a><a href="privacidad.html" data-i18n="privacy">Política de privacidad</a><span data-cookie-settings hidden></span></span>
    </div>
  </div>
</footer>'''

WA = '<a class="wa-fab" href="https://wa.me/34663625836" target="_blank" rel="noopener" aria-label="Escríbeme por WhatsApp" data-i18n-label="waBtn"><span class="wa-tip" aria-hidden="true" data-i18n="waBtn">Escríbeme por WhatsApp</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg></a>'

def seo_tags(fname, title_es, desc):
    if fname == '404.html':
        seo = '<meta name="robots" content="noindex">'
    else:
        url = SITE + '/' + ('' if fname == 'index.html' else fname)
        PAGES.append(url)
        seo = (f'<link rel="canonical" href="{url}">\n'
               f'<meta property="og:type" content="website">\n'
               f'<meta property="og:site_name" content="Escala Web">\n'
               f'<meta property="og:title" content="{title_es}">\n'
               f'<meta property="og:description" content="{desc}">\n'
               f'<meta property="og:url" content="{url}">\n'
               f'<meta property="og:locale" content="es_ES">\n'
               f'<meta property="og:image" content="{SITE}/og-image.png">\n'
               f'<meta property="og:image:width" content="1200">\n'
               f'<meta property="og:image:height" content="630">\n'
               f'<meta property="og:image:alt" content="Escala Web: tu web profesional, sin complicaciones.">\n'
               f'<meta name="twitter:card" content="summary_large_image">\n'
               f'<meta name="twitter:title" content="{title_es}">\n'
               f'<meta name="twitter:description" content="{desc}">\n'
               f'<meta name="twitter:image" content="{SITE}/og-image.png">')
        if fname == 'index.html':
            seo += '\n<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False) + '</script>'
    return seo

def page(fname, title_key, title_es, desc, body, wa=True):
    wa = True  # the WhatsApp button now shows on every page
    seo = seo_tags(fname, title_es, desc)
    html = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title_es}</title>
<meta name="description" content="{desc}">
{seo}
<meta name="theme-color" content="#050505">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/styles.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body data-title="{title_key}">
{header(fname)}
<main id="contenido">
{body}
</main>
{WA if wa else ''}
{footer()}
<script src="assets/i18n.js"></script>
<script src="assets/dust.js"></script>
<script src="assets/main.js"></script>
<script src="assets/consent.js"></script>
</body>
</html>
'''
    if fname == '404.html':
        # GitHub Pages serves 404.html at any missing path (e.g. /a/b/), so links must be root-absolute
        html = re.sub(r'(href|src)="(?!https?:|#|/)', r'\1="/', html)
    (OUT/fname).write_text(html)

def page_head(title_key, title_es, lead_key=None, lead_es='', crumb=True):
    c = f'<a class="crumb fade" href="index.html">{IC["back"]}<span data-i18n="home">Inicio</span></a>' if crumb else ''
    lead = f'<p class="lead fade d1" data-i18n="{lead_key}">{lead_es}</p>' if lead_key else ''
    return f'''<div class="wrap page-head">
  {c}
  <h1><span class="ln"><span class="ln-in" data-i18n="{title_key}">{title_es}</span></span></h1>
  {lead}
  {scalebar(True, False)}
</div>'''

SERV = [
 ('s1','Web corporativa','Una web completa para presentar tu empresa, tus servicios y tu forma de contacto.'),
 ('s2','Landing page','Una sola página enfocada en un producto, una campaña o captar clientes.'),
 ('s3','Web multilingüe','Tu web en español, inglés o italiano, pensada para clientes de distintos países.'),
 ('s4','Renovación de tu web','Actualizo tu web actual para que se vea moderna y funcione bien en el móvil.'),
]
FAQ = [
 ('q1','¿Cuánto cuesta una web?','a1','Depende de lo que necesites: cada proyecto es distinto. Escríbeme, cuéntame tu idea y te digo cuánto costaría.'),
 ('q2','¿Cuánto tiempo tarda?','a2','Una web puede estar lista en unos 2 días desde que tengo toda la información.'),
 ('q3','¿Qué tengo que darte?','a3','Toda la información que quieras que salga en tu web: textos, fotos, servicios y datos de contacto. Cuanta más información me des, mejor quedará tu web.'),
 ('q4','¿Tengo que encargarme del dominio y del alojamiento?','a4','El dominio sigue siendo tuyo: si ya tienes uno, conecto la web a él, sin necesidad de tus datos de pago. Si aún no tienes, te ayudo a registrarlo a tu nombre. El alojamiento corre de mi cuenta y está incluido en la tarifa.'),
 ('q5','¿La web se verá bien en el móvil?','a5','Sí. Cada web se diseña pensando primero en el teléfono, que es desde donde la mayoría de tus clientes la verán.'),
 ('q6','¿En qué idiomas puede estar mi web?','a6','En español, inglés e italiano, o en varios a la vez con un selector de idioma como el de esta web.'),
 ('q7','¿Qué significa que la web se crea con inteligencia artificial?','a7','Uso herramientas de inteligencia artificial para diseñar y programar más rápido. Yo dirijo el proyecto y reviso el resultado, para que la web quede como la necesitas.'),
 ('q8','¿Trabajas solo en Málaga?','a8','Estoy en Málaga, pero también trabajo a distancia con clientes de otros lugares.'),
]
def faq_list(items, rv=True):
    r = ' data-rv' if rv else ''
    return '<div class="faq">' + ''.join(f'<details{r}><summary>{t(q,qe)}<span class="plus" aria-hidden="true"></span></summary><div class="answer"><p data-i18n="{a}">{ae}</p></div></details>' for q,qe,a,ae in items) + '</div>'

def services_list():
    return '<ul class="services">' + ''.join(f'<li class="service" data-rv>{IC[k]}<h3 data-i18n="{k}t">{n}</h3><p data-i18n="{k}d">{d}</p></li>' for k,n,d in SERV) + '</ul>'

# ───────── index ─────────
# ───────── index: the dark home lives in src/home.html (own CSS + JS inline) ─────────
def home():
    src = (pathlib.Path(__file__).parent / 'src' / 'home.html').read_text()
    css = (pathlib.Path(__file__).parent / 'assets' / 'styles.css').read_text()
    faces = '\n'.join(l.replace('url(fonts/', 'url(assets/fonts/') for l in css.splitlines() if l.startswith('@font-face'))
    title = 'Escala Web · Diseño web en Málaga y a distancia'
    desc = 'Tu web profesional, sin complicaciones: lista en unos 2 días, Hosting incluido, con tu dominio, y en español, inglés e italiano. Entra y cuéntame tu idea.'
    html = (src.replace('<!--SEO-->', seo_tags('index.html', title, desc))
               .replace('<!--FAVICON-->', '<link rel="icon" href="favicon.ico" sizes="48x48">\n<link rel="icon" href="favicon.svg" type="image/svg+xml">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="manifest" href="site.webmanifest">')
               .replace('<!--FONTS-->', '<link rel="preload" href="assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>\n<style>' + faces + '</style>')
               .replace('<!--I18N-->', '<script src="assets/i18n.js"></script>\n<script src="assets/dust.js" defer></script>\n<script src="assets/consent.js"></script>'))
    (OUT/'index.html').write_text(html)
home()

# ───────── servicios ─────────
SDET = {
 's1': ('Una web con varias secciones que presenta tu empresa: quién eres, qué ofreces y cómo pueden contactarte.','Empresas y profesionales que necesitan una presencia seria y cuidada en internet.',
        ['Diseño a medida, pensado primero para el móvil','Las secciones que necesites: inicio, servicios, sobre vosotros, contacto…','Botones para llamar, escribir por WhatsApp o enviar un email','Alojamiento incluido y conexión a tu propio dominio']),
 's2': ('Una sola página pensada para un único objetivo: vender un producto, anunciar una campaña o conseguir nuevos clientes.','Lanzamientos, promociones y negocios que quieren empezar con algo sencillo y directo.',
        ['Un mensaje claro y un único objetivo','Llamadas a la acción siempre a mano','Diseño pensado primero para el móvil','Alojamiento incluido y conexión a tu propio dominio']),
 's3': ('Tu web en español, inglés o italiano, con un selector para que cada visitante elija su idioma.','Negocios con clientes de otros países, como los que trabajan con el turismo en la Costa del Sol.',
        ['Textos adaptados a cada idioma, no traducidos palabra por palabra','Selector de idioma que recuerda la elección del visitante','Diseño pensado primero para el móvil','Alojamiento incluido y conexión a tu propio dominio']),
 's4': ('Actualizo tu web actual para que se vea moderna, se entienda mejor y funcione bien en el móvil.','Empresas con una web antigua o que no se ve bien en el teléfono.',
        ['Diseño nuevo a partir de tu contenido actual','Adaptación completa al móvil','Textos y estructura más claros','Publicación incluida en la tarifa']),
}
blocks = ''
for i,(k,n,_) in enumerate(SERV):
    what, who, inc = SDET[k]
    lis = ''.join(f'<li>{IC["check"]}<span data-i18n="{k}i{j+1}">{x}</span></li>' for j,x in enumerate(inc))
    blocks += f'''
  <section class="ruled" id="{k}">
    <div class="wrap svc">
      <div class="svc-icon" data-rv>{IC[k]}</div>
      <div class="svc-main">
        <h2 data-i18n="{k}t" data-rv>{n}</h2>
        <p class="what" data-i18n="{k}what" data-rv>{what}</p>
        <div class="svc-cols">
          <div data-rv><h3 data-i18n="lblFor">Para quién es</h3><p data-i18n="{k}for">{who}</p></div>
          <div data-rv><h3 data-i18n="lblIncl">Qué incluye</h3><ul class="checks">{lis}</ul></div>
        </div>
      </div>
    </div>
  </section>'''
STEPS = [('st1','Me escribes','Me cuentas qué necesitas por WhatsApp, teléfono o email.'),('st2','Me envías la información','Todo lo que quieras que salga en tu web: textos, fotos, servicios y datos.'),('st3','Diseño tu web','Puede estar lista en unos 2 días desde que tengo toda la información.'),('st4','La revisamos juntos','Me dices qué te gusta y qué cambiarías.'),('st5','La publico','La conecto a tu dominio y la dejo publicada.')]
steps = ''.join(f'<li data-rv><strong data-i18n="{k}t">{a}</strong><span data-i18n="{k}d">{b}</span></li>' for k,a,b in STEPS)
page('servicios.html','tServ','Servicios · Escala Web','Webs corporativas, landing pages, webs multilingües y renovación de webs, desde Málaga y a distancia.', f'''
{page_head('servTitle','Lo que puedo hacer por tu empresa','svcLead','Diseño webs profesionales con ayuda de la inteligencia artificial. Pueden estar listas en unos 2 días desde que tengo toda tu información.')}
{blocks}
  <section class="ruled">
    <div class="wrap section">
      <p class="sec-label" data-i18n="procLabel">Proceso</p>
      <h2 data-i18n="procTitle" data-rv>Cómo trabajamos</h2>
      <div class="sec-content">
        <ol class="steps">{steps}</ol>
        <p class="note" data-rv>{IC["chat"]}<span data-i18n="servNote">Cada proyecto es distinto. Escríbeme y consúltame lo que necesites.</span></p>
        <a class="btn solid" href="contacto.html" data-rv><span data-i18n="ctaTalk">Hablemos de tu proyecto</span>{IC["arrow"]}</a>
      </div>
    </div>
  </section>''')

# ───────── sobre mí ─────────
page('sobre-mi.html','tAbout','Sobre mí · Escala Web','Facundo Di Lorenzo: diseño web con inteligencia artificial desde Málaga, en español, inglés e italiano.', f'''
{page_head('aboutTitle','Comercio internacional e inteligencia artificial','aboutLead','Diseño webs desde Málaga para empresas de aquí y de fuera.')}
  <div class="wrap about-grid">
    <div class="about-body">
      <div class="prose" data-rv><h2 data-i18n="bioTitle">Quién soy</h2><p data-i18n="bio1">Soy Facundo Di Lorenzo y vivo en Málaga. Me gradué en Bachillerato de Letras y ahora estudio Comercio Internacional mientras curso un máster de Inteligencia Artificial y sus skills.</p></div>
      <div class="prose" data-rv><h2 data-i18n="whyTitle">Por qué trabajo con inteligencia artificial</h2><p data-i18n="why1">Uso la inteligencia artificial para diseñar y construir webs más rápido, sin renunciar al cuidado. Así tu web puede estar lista en unos 2 días, y cada detalle lo reviso yo.</p></div>
      <div class="prose" data-rv><h2 data-i18n="langTitle">Clientes de cualquier lugar</h2><p data-i18n="lang1">Hablo español, inglés e italiano. Estoy en Málaga, pero también trabajo a distancia, así que puedo atenderte estés donde estés.</p></div>
      <dl class="facts" data-rv>
        <div class="fact"><dt data-i18n="fBase">Base</dt><dd>Málaga, España</dd></div>
        <div class="fact"><dt data-i18n="fLang">Idiomas</dt><dd data-i18n="fLangV">Español, inglés, italiano</dd></div>
        <div class="fact"><dt data-i18n="fStudy">Formación</dt><dd data-i18n="fStudyV">Comercio Internacional · Máster en IA</dd></div>
        <div class="fact"><dt data-i18n="fRemote">Modalidad</dt><dd data-i18n="fRemoteV">En Málaga y a distancia</dd></div>
      </dl>
      <div class="actions" data-rv>
        <a class="btn solid" href="contacto.html"><span data-i18n="ctaTalk">Hablemos de tu proyecto</span>{IC["arrow"]}</a>
      </div>
    </div>
  </div>''')

# ───────── preguntas frecuentes ─────────
page('preguntas-frecuentes.html','tFaq','Preguntas frecuentes · Escala Web','Precio, plazos, dominio, idiomas y cómo trabajo: respuestas a las dudas más habituales.', f'''
{page_head('faqEyebrow','Preguntas frecuentes','faqLead','Si tu duda no está aquí, escríbeme y consúltame.')}
  <div class="wrap section" style="padding-top:0">
    <div class="sec-content" style="grid-column:1/-1">
      {faq_list(FAQ)}
      <div class="actions" data-rv>
        <a class="btn solid" href="contacto.html"><span data-i18n="ctaTalk">Hablemos de tu proyecto</span>{IC["arrow"]}</a>
      </div>
    </div>
  </div>''')

# ───────── contacto ─────────
COPY_ICO = '<span class="copy-ico" aria-hidden="true"><svg class="ico i-copy" viewBox="0 0 24 24"><rect x="8" y="8" width="12" height="12" rx="2.5"/><path d="M16 8V6.5A2.5 2.5 0 0 0 13.5 4h-7A2.5 2.5 0 0 0 4 6.5v7A2.5 2.5 0 0 0 6.5 16H8"/></svg><svg class="ico i-check" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>'
page('contacto.html','tContact','Contacto · Escala Web','Cuéntame tu proyecto: teléfono y WhatsApp +34 663 625 836, email dilorenzo.facundo19@gmail.com.', f'''
  <section class="project-slide contact-hero">
    <div class="wrap slide">
      <a class="crumb fade" href="index.html">{IC["back"]}<span data-i18n="home">Inicio</span></a>
      <h1><span class="ln" style="display:block"><span class="ln-in" data-i18n="contTitle">Hablemos de tu proyecto</span></span></h1>
      <p class="slide-intro fade d1" data-i18n="briefIntro">Para que tu web sea realmente buena, cuando me escribas cuéntame:</p>
      <ul class="asks">
        <li class="fade d1"><strong data-i18n="b1t">Qué quieres</strong><span data-i18n="b1d">el tipo de web y para qué la necesitas.</span></li>
        <li class="fade d2"><strong data-i18n="b2t">Cómo la imaginas</strong><span data-i18n="b2d">estilo, colores, webs que te gusten como referencia.</span></li>
        <li class="fade d3"><strong data-i18n="b3t">Todo sobre ti</strong><span data-i18n="b3d">los detalles personales y profesionales de tu empresa: historia, servicios, clientes y lo que te diferencia.</span></li>
      </ul>
      <div class="slide-end fade d3">
        <p class="slide-outro" data-i18n="briefOutro">Cuanta más información me des, mejor quedará tu web.</p>
        <a class="btn light" href="#datos"><span data-i18n="toContact">Ver mis datos de contacto</span>{IC["down"]}</a>
      </div>
    </div>
  </section>

  <section id="datos">
    <div class="wrap section">
      <p class="sec-label" data-i18n="dataEyebrow">Datos de contacto</p>
      <h2 data-i18n="dataTitle" data-rv>Escríbeme o llámame</h2>
      <div class="sec-content">
        <div class="contact-list">
          <div class="contact-row" data-rv>
            <div><span class="lbl" data-i18n="cPhone">Teléfono y WhatsApp</span><span class="val" id="phone">+34 663 625 836</span></div>
            <button class="copy" type="button" id="copy-phone" data-copy="+34663625836">{COPY_ICO}<span class="copy-txt" data-i18n="copy" aria-live="polite">Copiar</span></button>
          </div>
          <div class="contact-row" data-rv>
            <div><span class="lbl" data-i18n="cMail">Email</span><span class="val" id="mail">dilorenzo.facundo19@gmail.com</span></div>
            <button class="copy" type="button" id="copy-mail" data-copy="dilorenzo.facundo19@gmail.com">{COPY_ICO}<span class="copy-txt" data-i18n="copy" aria-live="polite">Copiar</span></button>
          </div>
        </div>
        <a class="btn solid" href="https://wa.me/34663625836" target="_blank" rel="noopener" data-rv>{IC["chat"]}<span data-i18n="waBtn">Escríbeme por WhatsApp</span></a>
        <p class="contact-place" data-rv>{IC["pin"]}<span data-i18n="place">En Málaga y también a distancia</span></p>
      </div>
    </div>
  </section>''', wa=False)

# ───────── legal ─────────
LEGAL = {
'es': '''<dl class="legal-table"><dt>Titular</dt><dd>Facundo Di Lorenzo</dd><dt>Actividad</dt><dd>Diseño de páginas web (Escala Web)</dd><dt>Localidad</dt><dd>Málaga, España</dd><dt>Email</dt><dd>dilorenzo.facundo19@gmail.com</dd><dt>Teléfono</dt><dd>+34 663 625 836</dd></dl>
<h2>Objeto</h2><p>Esta web presenta los servicios de diseño web de Escala Web y la forma de contactar con su titular. Su uso implica la aceptación de este aviso legal.</p>
<h2>Propiedad intelectual</h2><p>Los textos, el diseño, la marca Escala Web y la fotografía de esta web pertenecen a su titular. No se pueden copiar ni reutilizar sin su permiso.</p>
<h2>Responsabilidad</h2><p>El titular procura que la información de esta web sea correcta y esté actualizada, pero no se responsabiliza de errores puntuales ni del contenido de webs externas enlazadas, como WhatsApp.</p>
<h2>Legislación aplicable</h2><p>Este aviso legal se rige por la legislación española, en particular por la Ley 34/2002 de servicios de la sociedad de la información y de comercio electrónico (LSSI).</p>''',
'en': '''<dl class="legal-table"><dt>Owner</dt><dd>Facundo Di Lorenzo</dd><dt>Activity</dt><dd>Web design (Escala Web)</dd><dt>Location</dt><dd>Málaga, Spain</dd><dt>Email</dt><dd>dilorenzo.facundo19@gmail.com</dd><dt>Phone</dt><dd>+34 663 625 836</dd></dl>
<h2>Purpose</h2><p>This website presents Escala Web's web design services and how to contact its owner. Using it implies accepting this legal notice.</p>
<h2>Intellectual property</h2><p>The texts, design, the Escala Web brand and the photograph on this website belong to its owner. They may not be copied or reused without permission.</p>
<h2>Liability</h2><p>The owner tries to keep the information on this website accurate and up to date, but is not responsible for occasional errors or for the content of linked external websites, such as WhatsApp.</p>
<h2>Applicable law</h2><p>This legal notice is governed by Spanish law, in particular Law 34/2002 on information society services and electronic commerce (LSSI).</p>''',
'it': '''<dl class="legal-table"><dt>Titolare</dt><dd>Facundo Di Lorenzo</dd><dt>Attività</dt><dd>Progettazione di siti web (Escala Web)</dd><dt>Località</dt><dd>Málaga, Spagna</dd><dt>Email</dt><dd>dilorenzo.facundo19@gmail.com</dd><dt>Telefono</dt><dd>+34 663 625 836</dd></dl>
<h2>Oggetto</h2><p>Questo sito presenta i servizi di web design di Escala Web e come contattarne il titolare. Il suo utilizzo implica l'accettazione di queste note legali.</p>
<h2>Proprietà intellettuale</h2><p>I testi, il design, il marchio Escala Web e la fotografia di questo sito appartengono al titolare. Non possono essere copiati né riutilizzati senza il suo permesso.</p>
<h2>Responsabilità</h2><p>Il titolare cerca di mantenere le informazioni di questo sito corrette e aggiornate, ma non è responsabile di errori occasionali né del contenuto dei siti esterni collegati, come WhatsApp.</p>
<h2>Legge applicabile</h2><p>Queste note legali sono regolate dalla legge spagnola, in particolare dalla Legge 34/2002 sui servizi della società dell'informazione e il commercio elettronico (LSSI).</p>''',
}
PRIV = {
'es': '''<dl class="legal-table"><dt>Responsable</dt><dd>Facundo Di Lorenzo (Escala Web), Málaga, España</dd><dt>Contacto</dt><dd>dilorenzo.facundo19@gmail.com</dd></dl>
<h2>Qué datos se tratan</h2><p>Esta web no tiene formularios ni pide datos. Si aceptas las cookies, Google Ads registra de forma técnica tu visita y si pulsas un botón de contacto (ver «Cookies»). Aparte de eso, solo se tratan los datos que tú decides enviar al escribir por email o WhatsApp o al llamar: tu nombre, tus datos de contacto y la información de tu proyecto.</p>
<h2>Para qué se usan</h2><p>Para responderte, preparar tu web y mantener el contacto durante el proyecto. La base legal es tu consentimiento al escribir y la aplicación de medidas precontractuales que tú solicitas.</p>
<h2>Cuánto tiempo se guardan</h2><p>Mientras dure la relación y, después, solo el tiempo que exija la ley.</p>
<h2>Con quién se comparten</h2><p>Con nadie, salvo los proveedores del canal que elijas para escribir (por ejemplo, WhatsApp o el proveedor de correo) y, solo si aceptas las cookies, Google Ads, que mide los contactos que llegan desde un anuncio. Cada uno trata los datos según sus propias políticas.</p>
<h2 id="cookies">Cookies y almacenamiento</h2><p>Esta web guarda en tu navegador el idioma que eliges y tu respuesta al aviso de cookies, para recordarlos en la siguiente visita. Esto es técnico y no necesita tu permiso.</p><p>Si pulsas «Aceptar» en el aviso, se activan las cookies de Google Ads (Google Ireland Ltd.). Sirven solo para medir si los anuncios de Escala Web funcionan: cuentan cuántas personas que llegan desde un anuncio pulsan después en WhatsApp, el teléfono o el email. No se usan para mostrarte publicidad personalizada. Duran como máximo 90 días. Si pulsas «Rechazar», no se carga nada de Google.</p><p>Puedes cambiar tu decisión cuando quieras con el enlace «Cookies» del pie de página. Las tipografías se sirven desde la propia web.</p>
<h2>Tus derechos</h2><p>Puedes pedir acceder a tus datos, corregirlos, borrarlos, oponerte a su uso, limitarlo o llevarlos a otro servicio escribiendo a dilorenzo.facundo19@gmail.com. Si crees que no se han respetado tus derechos, puedes reclamar ante la Agencia Española de Protección de Datos (aepd.es).</p>''',
'en': '''<dl class="legal-table"><dt>Controller</dt><dd>Facundo Di Lorenzo (Escala Web), Málaga, Spain</dd><dt>Contact</dt><dd>dilorenzo.facundo19@gmail.com</dd></dl>
<h2>What data is processed</h2><p>This website has no forms and does not ask for data. If you accept cookies, Google Ads technically records your visit and whether you tap a contact button (see "Cookies"). Apart from that, only the data you choose to send when you write by email or WhatsApp or call is processed: your name, your contact details and the information about your project.</p>
<h2>What it is used for</h2><p>To reply to you, prepare your website and stay in touch during the project. The legal basis is your consent when you write and pre-contractual steps taken at your request.</p>
<h2>How long it is kept</h2><p>For as long as the working relationship lasts and, after that, only as long as the law requires.</p>
<h2>Who it is shared with</h2><p>Nobody, except the providers of the channel you choose to write through (for example WhatsApp or your email provider) and, only if you accept cookies, Google Ads, which measures contacts that come from an ad. Each processes data under its own policies.</p>
<h2 id="cookies-en">Cookies and storage</h2><p>This website stores the language you choose and your answer to the cookie notice in your browser, to remember them on your next visit. This is technical and does not need your permission.</p><p>If you press "Accept" on the notice, Google Ads cookies (Google Ireland Ltd.) are enabled. They are used only to measure whether Escala Web's ads work: they count how many people who arrive from an ad then tap WhatsApp, the phone number or the email. They are not used to show you personalised advertising. They last 90 days at most. If you press "Reject", nothing from Google is loaded.</p><p>You can change your choice at any time with the "Cookies" link in the footer. Fonts are served from this website itself.</p>
<h2>Your rights</h2><p>You can ask to access, correct or delete your data, object to or restrict its use, or move it to another service by writing to dilorenzo.facundo19@gmail.com. If you believe your rights have not been respected, you can complain to the Spanish Data Protection Agency (aepd.es).</p>''',
'it': '''<dl class="legal-table"><dt>Titolare del trattamento</dt><dd>Facundo Di Lorenzo (Escala Web), Málaga, Spagna</dd><dt>Contatto</dt><dd>dilorenzo.facundo19@gmail.com</dd></dl>
<h2>Quali dati vengono trattati</h2><p>Questo sito non ha moduli e non chiede dati. Se accetti i cookie, Google Ads registra in modo tecnico la tua visita e se tocchi un pulsante di contatto (vedi «Cookie»). Oltre a questo, vengono trattati solo i dati che decidi di inviare quando scrivi via email o WhatsApp o quando chiami: il tuo nome, i tuoi contatti e le informazioni sul tuo progetto.</p>
<h2>A cosa servono</h2><p>A risponderti, preparare il tuo sito e restare in contatto durante il progetto. La base giuridica è il tuo consenso quando scrivi e le misure precontrattuali che richiedi.</p>
<h2>Per quanto tempo vengono conservati</h2><p>Per tutta la durata del rapporto e, in seguito, solo per il tempo richiesto dalla legge.</p>
<h2>Con chi vengono condivisi</h2><p>Con nessuno, tranne i fornitori del canale che scegli per scrivere (per esempio WhatsApp o il tuo provider di posta) e, solo se accetti i cookie, Google Ads, che misura i contatti che arrivano da un annuncio. Ognuno tratta i dati secondo le proprie politiche.</p>
<h2 id="cookies-it">Cookie e memorizzazione</h2><p>Questo sito salva nel tuo browser la lingua che scegli e la tua risposta all'avviso sui cookie, per ricordarle alla visita successiva. Si tratta di dati tecnici che non richiedono il tuo consenso.</p><p>Se premi «Accetta» nell'avviso, si attivano i cookie di Google Ads (Google Ireland Ltd.). Servono solo a misurare se gli annunci di Escala Web funzionano: contano quante persone arrivate da un annuncio toccano poi WhatsApp, il telefono o l'email. Non vengono usati per mostrarti pubblicità personalizzata. Durano al massimo 90 giorni. Se premi «Rifiuta», non viene caricato nulla di Google.</p><p>Puoi cambiare la tua scelta in qualsiasi momento con il link «Cookie» a piè di pagina. I caratteri tipografici sono serviti dal sito stesso.</p>
<h2>I tuoi diritti</h2><p>Puoi chiedere di accedere ai tuoi dati, correggerli, cancellarli, opporti al loro uso, limitarlo o trasferirli a un altro servizio scrivendo a dilorenzo.facundo19@gmail.com. Se ritieni che i tuoi diritti non siano stati rispettati, puoi presentare reclamo all'Agenzia spagnola per la protezione dei dati (aepd.es).</p>''',
}
UPD = {'es':'Última actualización: diciembre de 2026.','en':'Last updated: December 2026.','it':'Ultimo aggiornamento: dicembre 2026.'}
def legal_blocks(d):
    return ''.join(f'<div lang="{l}" data-lang-block="{l}"{"" if l=="es" else " hidden"}>{d[l]}<p class="meta">{UPD[l]}</p></div>' for l in ('es','en','it'))
page('aviso-legal.html','tLegal','Aviso legal · Escala Web','Aviso legal de Escala Web.', f'''
{page_head('legalNotice','Aviso legal','legalLead','Información sobre el titular de esta web.')}
  <div class="wrap legal"><div class="legal-body">{legal_blocks(LEGAL)}</div></div>''')
page('privacidad.html','tPrivacy','Política de privacidad · Escala Web','Política de privacidad de Escala Web.', f'''
{page_head('privacy','Política de privacidad','privacyLead','Cómo se tratan tus datos cuando visitas esta web o me escribes.')}
  <div class="wrap legal"><div class="legal-body">{legal_blocks(PRIV)}</div></div>''')

# ───────── 404 ─────────
page('404.html','t404','Página no encontrada · Escala Web','Página no encontrada.', f'''
  <div class="wrap page-head notfound">
    <h1><span class="ln"><span class="ln-in" data-i18n="nfTitle">Esta página no existe</span></span></h1>
    <p class="lead fade d1" data-i18n="nfLead">Puede que el enlace esté mal escrito o que la página ya no exista.</p>
    {scalebar(True, False)}
    <div class="actions fade d2"><a class="btn solid" href="index.html">{IC["back"]}<span data-i18n="backHome">Volver al inicio</span></a></div>
  </div>''')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in PAGES) + '</urlset>\n')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
(OUT/'CNAME').write_text(SITE.split('//')[1] + '\n')
print('ok')
