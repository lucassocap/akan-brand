#!/usr/bin/env python3
"""Blog estático + sitemap para soyakan.com / soyitza.com (sin dependencias).

Uso (desde la raíz del repo):
  python3 scripts/build_blog.py                 # publica: blog/ + sitemap.xml + bloque blog de llms.txt
  python3 scripts/build_blog.py --check         # solo valida los .md (frontmatter, fuentes, cumplimiento)
  python3 scripts/build_blog.py --preview DIR   # TODOS los artículos (borradores incluidos) en DIR, con
                                                # noindex y CSS de producción, para la revisión médica.
                                                # DIR debe estar FUERA del repo.

Reglas:
- Fuente: content/blog/<slug>.md (formato en docs/FORMATO_BLOG.md).
- Se publica solo `estado: aprobado` con `fecha` <= hoy (hora de CDMX) y `revisado_por` con nombre real.
  Un borrador nunca se escribe en blog/, ni en el sitemap, ni en el hub, ni en llms.txt.
- Sin artículos publicados no existe /blog/ (no hay hub vacío indexable).
- content/, scripts/ y docs/ no se despliegan (.vercelignore).
"""
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CONTENT = os.path.join(ROOT, 'content', 'blog')
LEYENDA = 'Información educativa. No sustituye la consulta médica.'
PENDIENTE = '[pendiente médica]'

# Moléculas / marcas de medicamentos que no pueden aparecer (LGS art. 310: no anunciar Rx al público).
RX_PROHIBIDOS = ['finasterid', 'minoxidil', 'dutasterid', 'sildenafil', 'tadalafil', 'vardenafil',
                 'metformin', 'espironolact', 'anticonceptiv', 'clomifen', 'letrozol', 'viagra', 'cialis',
                 'propecia', 'rogaine', 'regaine']
PROMESAS = [r'(?<!no tiene )\bcura\b', r'\bcurar\b', r'garantiza', r'100 ?%', r'resultados? (seguros|garantizad)',
            r'antes y despu[eé]s', r'milagro']


def brand():
    robots = open(os.path.join(ROOT, 'robots.txt'), encoding='utf-8').read()
    if 'soyakan.com' in robots:
        return dict(
            key='akan', site='https://soyakan.com', name='AKAN', src='faq.html', org='https://soyakan.com/#org',
            static=[('/', 'index.html', '1.0'), ('/tienda.html', 'tienda.html', '0.9'),
                    ('/faq.html', 'faq.html', '0.8'), ('/legal.html', 'legal.html', '0.3'),
                    ('/brand.html', 'brand.html', '0.2')],
            og='https://soyakan.com/assets/premium/og_akan_light.jpg', cta=('/quiz.html', 'Haz tu evaluación médica en línea'),
            hub_title='Blog AKAN — Salud masculina, en claro',
            hub_desc='Artículos educativos sobre caída de cabello, hábitos de salud del hombre y telemedicina en México, con fuentes.',
        )
    return dict(
        key='itza', site='https://soyitza.com', name='Itzá', src='preguntas.html', org='https://soyitza.com/#organization',
        static=[('/', 'index.html', '1.0'), ('/tienda.html', 'tienda.html', '0.9'),
                ('/preguntas.html', 'preguntas.html', '0.8'), ('/legal.html', 'legal.html', '0.4'),
                ('/brand.html', 'brand.html', '0.3')],
        og='https://soyitza.com/assets/photography/unsplash/og-sonrisa.jpg', cta=('/preguntas.html', 'Preguntas frecuentes'),
        hub_title='Blog Itzá — Tu cuerpo, en claro',
        hub_desc='Artículos educativos sobre nutrición, sueño, ciclo menstrual y SOP, con fuentes médicas. Información educativa.',
    )


# ---------------------------------------------------------------- parser
def parse(path):
    raw = open(path, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
    if not m:
        raise ValueError(f'{path}: falta el frontmatter ---')
    meta, cur = {}, None
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        if line.startswith('  - ') and cur:
            meta[cur].append([x.strip() for x in line[4:].split(' | ', 1)])
        elif re.match(r'^[a-z_]+:', line):
            k, v = line.split(':', 1)
            v = v.strip()
            if v == '':
                meta[k] = []
                cur = k
            else:
                meta[k] = v
                cur = None
    meta['body'] = m.group(2).strip()
    meta['file'] = os.path.relpath(path, ROOT)
    return meta


def check(a, b):
    err = []
    for k in ('titulo', 'slug', 'descripcion', 'fecha', 'estado', 'keyword', 'revisado_por', 'fuentes'):
        if not a.get(k):
            err.append(f'falta {k}')
    if a.get('slug') and not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', a['slug']):
        err.append('slug inválido')
    if a.get('estado') not in ('borrador', 'aprobado'):
        err.append('estado debe ser borrador|aprobado')
    try:
        dt.date.fromisoformat(a.get('fecha', ''))
    except ValueError:
        err.append('fecha no es AAAA-MM-DD')
    if len(a.get('descripcion', '')) > 160:
        err.append(f"descripcion de {len(a['descripcion'])} caracteres (máx. 160)")
    if isinstance(a.get('fuentes'), list) and len(a['fuentes']) < 3:
        err.append('menos de 3 fuentes')
    for f in a.get('fuentes') or []:
        if len(f) < 2 or not f[1].startswith('http'):
            err.append(f'fuente sin URL: {f[0][:60]}')
    if a.get('estado') == 'aprobado' and PENDIENTE in a.get('revisado_por', ''):
        err.append('aprobado sin revisor real en revisado_por')
    texto = ' '.join([a.get('titulo', ''), a.get('descripcion', ''), a.get('body', '')] +
                     [' '.join(x) for x in a.get('faq') or []]).lower()
    for w in RX_PROHIBIDOS:
        if w in texto:
            err.append(f'nombra un medicamento con receta: «{w}»')
    for p in PROMESAS:
        if re.search(p, texto):
            err.append(f'posible promesa/claim: /{p}/')
    if re.search(r'^# ', a.get('body', ''), re.M):
        err.append('el cuerpo no debe tener H1 (# )')
    if b['key'] == 'itza' and a.get('categoria') in ('ciclo', 'sop'):
        if re.search(r'/tienda|/quiz|inositol|suplemento', a.get('body', ''), re.I):
            err.append('artículo de ciclo/SOP enlaza o menciona productos/suplementos')
    return err


# ---------------------------------------------------------------- markdown mínimo
def slugify(s):
    s = s.lower()
    for x, y in zip('áéíóúüñ¿?¡!', 'aeiouun    '):
        s = s.replace(x, y)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60]


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)',
               lambda m: f'<a href="{m.group(2)}"' + (' rel="noopener"' if m.group(2).startswith('http') else '') + f'>{m.group(1)}</a>', t)
    t = re.sub(r'\[(\d{1,2})\]', r'<sup><a href="#fuente-\1">[\1]</a></sup>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])', r'<em>\1</em>', t)
    return t


def md(body):
    out, toc = [], []
    for block in re.split(r'\n\s*\n', body):
        lines = block.strip().splitlines()
        if not lines:
            continue
        first = lines[0]
        if first.startswith('### '):
            out.append(f'<h3>{inline(first[4:])}</h3>')
            rest = '\n'.join(lines[1:]).strip()
            if rest:
                out.append(f'<p>{inline(" ".join(rest.split()))}</p>')
        elif first.startswith('## '):
            hid = slugify(first[3:])
            toc.append((hid, first[3:]))
            out.append(f'<h2 id="{hid}">{inline(first[3:])}</h2>')
            rest = '\n'.join(lines[1:]).strip()
            if rest:
                out.append(md(rest)[0])
        elif all(re.match(r'^[-*] ', l) for l in lines):
            out.append('<ul>' + ''.join(f'<li>{inline(l[2:])}</li>' for l in lines) + '</ul>')
        elif all(re.match(r'^\d+\. ', l) for l in lines):
            out.append('<ol>' + ''.join('<li>' + inline(re.sub(r'^\d+\. ', '', l)) + '</li>' for l in lines) + '</ol>')
        elif first.startswith('> '):
            out.append('<blockquote><p>' + inline(' '.join(l.lstrip('> ') for l in lines)) + '</p></blockquote>')
        else:
            out.append(f'<p>{inline(" ".join(" ".join(lines).split()))}</p>')
    return '\n'.join(out), toc


def plain_words(body):
    return len(re.findall(r'\w+', re.sub(r'\[[^\]]*\]\([^)]*\)|[#*>\-\[\]]', ' ', body)))


# ---------------------------------------------------------------- plantilla (sale del diseño actual del sitio)
def chrome(b):
    src = open(os.path.join(ROOT, b['src']), encoding='utf-8').read()
    pwa = re.search(r'<!-- pwa:inicio -->.*?<!-- pwa:fin -->', src, re.S)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S).group(1))
    graph = ld.get('@graph', [ld])
    org = next(n for n in graph if n.get('@type') == 'Organization')
    web = next(n for n in graph if n.get('@type') == 'WebSite')
    if b['key'] == 'akan':
        style = re.search(r'<style>(.*?)</style>', src, re.S).group(1)
        fonts = '\n'.join(re.findall(r'<link rel="preconnect"[^>]*>|<link href="https://fonts\.googleapis[^>]*>', src))
        head_css = fonts + '\n<style>' + style + AKAN_EXTRA + '</style>'
        nav = re.search(r'<nav class="top">.*?</nav>', src, re.S).group(0)
        foot = '<div id="akan-footer"></div>\n<script src="assets/footer.js"></script>'
    else:
        style = re.search(r'<style>(.*?)</style>', src, re.S).group(1)
        head_css = ('<link rel="stylesheet" href="assets/css/tokens.css">\n<link rel="stylesheet" href="assets/css/site.css">\n'
                    '<style>' + style + ITZA_EXTRA + '</style>')
        nav = re.search(r'<nav class="nav">.*?</nav>', src, re.S).group(0)
        foot = re.search(r'<footer>.*?</footer>', src, re.S).group(0)
    return dict(pwa=pwa.group(0) if pwa else '', css=head_css, nav=nav, foot=foot, org=org, web=web)


AKAN_EXTRA = '''
.art h2{margin:30px 0 8px}.art h3{margin-top:18px}.art p+p,.art ul+p,.art ol+p,.art p+ul,.art p+ol{margin-top:12px}
.art ul,.art ol{padding-left:22px}.art li{margin-top:6px}.art blockquote{border-left:3px solid var(--jade);padding-left:14px;margin:14px 0}
.art sup a{text-decoration:none;font-size:12px}.meta{font-size:13.5px;color:var(--ink-soft);margin-top:12px}
.fuentes ol{padding-left:22px}.fuentes li{font-size:14px;margin-top:8px;word-break:break-word}
.cards{display:grid;gap:14px}.cards a{display:block;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px 22px;text-decoration:none}
.cards a:hover{border-color:var(--jade)}.cards b{display:block;color:var(--forest);font-size:17px;line-height:1.35}.cards span{font-size:14px;color:var(--ink-soft)}
.borrador{background:#FFF2D9;border:1px solid #E8C67A;color:#6B4A0E;border-radius:12px;padding:10px 14px;font-size:14px;margin-top:104px}
.borrador+.crumbs{padding-top:14px}
'''
ITZA_EXTRA = '''
.art h2{margin-top:var(--sp-4)}.art h3{margin-top:var(--sp-3);font-family:var(--itza-texto);font-size:1.1rem}
.art p,.art ul,.art ol{margin-top:12px;max-width:70ch}.art ul,.art ol{padding-left:22px}.art li{margin-top:6px}
.art blockquote{border-left:3px solid var(--itza-turquesa);padding-left:14px;margin:14px 0}.art sup a{text-decoration:none;font-size:.75rem}
.meta{font-size:var(--fs-small);opacity:.75;margin-top:8px}.fuentes li{font-size:var(--fs-small);margin-top:8px;word-break:break-word}
.aviso{margin-top:var(--sp-3)}.cards{display:grid;gap:12px;margin-top:var(--sp-2)}.cards a{display:block;text-decoration:none;color:inherit}
.cards b{display:block;font-size:1.08rem}.cards span{font-size:var(--fs-small);opacity:.8}
.borrador{background:#FFF2D9;border:1px solid #E8C67A;color:#6B4A0E;border-radius:12px;padding:10px 14px;font-size:.9rem;margin-bottom:12px}
'''


def fecha_larga(d):
    meses = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
    d = dt.date.fromisoformat(d)
    return f'{d.day} de {meses[d.month - 1]} de {d.year}'


def head(b, c, title, desc, url, og_type, ld, base, noindex):
    robots = 'noindex,nofollow' if noindex else 'index,follow,max-image-preview:large'
    return f'''<!DOCTYPE html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="{base}">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="es-MX" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
{c['pwa']}
<meta property="og:site_name" content="{b['name']}">
<meta property="og:locale" content="es_MX">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{b['og']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{b['og']}">
{c['css']}
<script src="assets/analytics-config.js"></script>
<script src="assets/analytics.js"></script>
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
'''


def render_article(b, c, a, base, preview=False):
    url = f"{b['site']}/blog/{a['slug']}.html"
    body_html, toc = md(a['body'])
    revisor = a['revisado_por']
    pend = PENDIENTE in revisor
    fuentes = a.get('fuentes') or []
    faq = a.get('faq') or []
    words = plain_words(a['body'])
    article = {
        '@type': 'BlogPosting', '@id': url + '#article', 'headline': a['titulo'][:110], 'description': a['descripcion'],
        'datePublished': a['fecha'], 'dateModified': a.get('actualizado', a['fecha']), 'inLanguage': 'es-MX',
        'mainEntityOfPage': {'@id': url + '#webpage'}, 'author': {'@id': b['org']}, 'publisher': {'@id': b['org']},
        'image': b['og'], 'keywords': '; '.join([a['keyword']] + [x.strip() for x in a.get('secundarias', '').split(';') if x.strip()]),
        'wordCount': words, 'articleSection': a.get('categoria', 'salud'),
        'citation': [{'@type': 'CreativeWork', 'name': f[0], 'url': f[1]} for f in fuentes if len(f) > 1],
    }
    page = {'@type': 'MedicalWebPage', '@id': url + '#webpage', 'url': url, 'name': a['titulo'], 'description': a['descripcion'],
            'inLanguage': 'es-MX', 'isPartOf': {'@id': b['site'] + '/#website'}, 'publisher': {'@id': b['org']},
            'breadcrumb': {'@id': url + '#breadcrumb'}, 'mainEntity': {'@id': url + '#article'},
            'audience': {'@type': 'PeopleAudience', 'audienceType': 'Público general'}}
    if not pend:
        page['lastReviewed'] = a.get('revisado_fecha', a['fecha'])
        page['reviewedBy'] = {'@type': 'Person', 'name': revisor.split(',')[0].strip(), 'jobTitle': 'Médica cirujana'}
    graph = [c['org'], c['web'], page, article,
             {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
                 {'@type': 'ListItem', 'position': 1, 'name': 'Inicio', 'item': b['site'] + '/'},
                 {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': b['site'] + '/blog/'},
                 {'@type': 'ListItem', 'position': 3, 'name': a['titulo'], 'item': url}]}]
    if faq:
        graph.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q[0], 'acceptedAnswer': {'@type': 'Answer', 'text': q[1] if len(q) > 1 else ''}} for q in faq]})
    ld = {'@context': 'https://schema.org', '@graph': graph}
    title = f"{a['titulo']} | {b['name']}"
    if len(title) > 68:
        title = a['titulo']
    out = head(b, c, title, a['descripcion'], url, 'article', ld, base, noindex=preview or pend)
    src_html = ''.join(f'<li id="fuente-{i}">{html.escape(f[0])}. <a href="{html.escape(f[1])}" rel="noopener">{html.escape(f[1])}</a></li>'
                       for i, f in enumerate(fuentes, 1) if len(f) > 1)
    faq_html = ''.join(f'<h3>{html.escape(q[0])}</h3><p>{html.escape(q[1] if len(q) > 1 else "")}</p>' for q in faq)
    banner = (f'<p class="borrador"><b>BORRADOR para revisión médica.</b> No publicado. Estado: {a["estado"]}. '
              f'Archivo: {a["file"]}</p>') if preview else ''
    rev = html.escape(revisor)
    meta_line = (f'<p class="meta">Publicado el <time datetime="{a["fecha"]}">{fecha_larga(a["fecha"])}</time> · '
                 f'Por el equipo editorial de {b["name"]} · Revisado por: {rev} · {max(1, round(words / 200))} min de lectura</p>')
    cta = f'<a href="{b["cta"][0]}">{b["cta"][1]} →</a>'
    if b['key'] == 'akan':
        main = f'''<body>
{c['nav']}
<main class="wrap">
{banner}
<nav class="crumbs" aria-label="Ruta de navegación"><ol><li><a href="/">Inicio</a></li><li><a href="/blog/">Blog</a></li><li aria-current="page">{html.escape(a['titulo'])}</li></ol></nav>
<article>
<header><h1>{html.escape(a['titulo'])}</h1>{meta_line}</header>
<section class="art">
{body_html}
</section>
{f'<section class="art" id="preguntas"><h2>Preguntas frecuentes</h2>{faq_html}</section>' if faq else ''}
<section class="fuentes" id="fuentes"><h2>Fuentes</h2><ol>{src_html}</ol></section>
</article>
<p class="hl">{LEYENDA} Si tienes síntomas que te preocupan, consulta a un médico. En una urgencia llama al 911.</p>
<div class="end">{cta}</div>
</main>
{c['foot']}
</body>
</html>
'''
    else:
        main = f'''<body class="itza-body">
{c['nav']}
<section>
  <div class="doc">
    {banner}
    <p class="migas"><a href="/">Inicio</a> › <a href="/blog/">Blog</a> › {html.escape(a['titulo'])}</p>
    <article>
    <div class="itza-kicker">Itzá · en claro</div>
    <h1>{html.escape(a['titulo'])}</h1>
    {meta_line}
    <div class="art">
{body_html}
    </div>
    {f'<div class="art" id="preguntas"><h2>Preguntas frecuentes</h2>{faq_html}</div>' if faq else ''}
    <div class="fuentes" id="fuentes"><h2>Fuentes</h2><ol>{src_html}</ol></div>
    </article>
    <p class="card aviso">{LEYENDA} Si tienes síntomas que te preocupan, consulta a tu médico. En una urgencia llama al 911.</p>
    <p class="meta">{cta}</p>
  </div>
</section>
{c['foot']}
</body>
</html>
'''
    return out + main


def render_hub(b, c, arts, base):
    url = b['site'] + '/blog/'
    items = [{'@type': 'ListItem', 'position': i, 'url': f"{b['site']}/blog/{a['slug']}.html", 'name': a['titulo']}
             for i, a in enumerate(arts, 1)]
    ld = {'@context': 'https://schema.org', '@graph': [c['org'], c['web'],
          {'@type': 'CollectionPage', '@id': url + '#webpage', 'url': url, 'name': b['hub_title'], 'description': b['hub_desc'],
           'inLanguage': 'es-MX', 'isPartOf': {'@id': b['site'] + '/#website'}, 'publisher': {'@id': b['org']},
           'mainEntity': {'@type': 'ItemList', 'itemListElement': items}}]}
    cards = ''.join(f'<a href="/blog/{a["slug"]}.html"><b>{html.escape(a["titulo"])}</b><span>{html.escape(a["descripcion"])}</span></a>'
                    for a in arts)
    out = head(b, c, b['hub_title'], b['hub_desc'], url, 'website', ld, base, noindex=False)
    if b['key'] == 'akan':
        body = f'''<body>
{c['nav']}
<main class="wrap">
<nav class="crumbs" aria-label="Ruta de navegación"><ol><li><a href="/">Inicio</a></li><li aria-current="page">Blog</li></ol></nav>
<header><h1>Blog</h1><p class="sub">{html.escape(b['hub_desc'])}</p></header>
<div class="cards">{cards}</div>
<p class="hl">{LEYENDA}</p>
</main>
{c['foot']}
</body>
</html>
'''
    else:
        body = f'''<body class="itza-body">
{c['nav']}
<section>
  <div class="doc">
    <p class="migas"><a href="/">Inicio</a> › Blog</p>
    <div class="itza-kicker">Itzá · en claro</div>
    <h1>Blog</h1>
    <p>{html.escape(b['hub_desc'])}</p>
    <div class="cards">{''.join('<div class="card">' + x + '</a></div>' for x in cards.split('</a>') if x.strip())}</div>
    <p class="card aviso">{LEYENDA}</p>
  </div>
</section>
{c['foot']}
</body>
</html>
'''
    return out + body


# ---------------------------------------------------------------- sitemap / llms
def git_date(rel):
    try:
        d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', rel], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        d = ''
    return d or dt.date.today().isoformat()


def sitemap(b, arts):
    rows = []
    for loc, f, prio in b['static']:
        if os.path.exists(os.path.join(ROOT, f)):
            rows.append((b['site'] + loc, git_date(f), prio))
    if arts:
        rows.append((b['site'] + '/blog/', max(a.get('actualizado', a['fecha']) for a in arts), '0.7'))
        rows += [(f"{b['site']}/blog/{a['slug']}.html", a.get('actualizado', a['fecha']), '0.6') for a in arts]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- Generado por scripts/build_blog.py: solo páginas públicas e indexables. Lo privado (robots.txt) y los',
           '     borradores del blog NO van aquí. lastmod = último commit de cada página o fecha del artículo. -->',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for loc, mod, prio in rows:
        xml.append(f'  <url><loc>{loc}</loc><lastmod>{mod}</lastmod><priority>{prio}</priority>'
                   f'<xhtml:link rel="alternate" hreflang="es-MX" href="{loc}"/></url>')
    xml.append('</urlset>\n')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(xml))


def llms(b, arts):
    p = os.path.join(ROOT, 'llms.txt')
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'\n## Blog\n.*?(?=\n## |\Z)', '\n', s, flags=re.S)
    if arts:
        block = '\n## Blog\n\n' + ''.join(f"- [{a['titulo']}]({b['site']}/blog/{a['slug']}.html): {a['descripcion']}\n" for a in arts)
        s = re.sub(r'\n## Políticas', block + '\n## Políticas', s, count=1) if '\n## Políticas' in s else s.rstrip() + '\n' + block
    open(p, 'w', encoding='utf-8').write(re.sub(r'\n{3,}', '\n\n', s))


def main():
    b = brand()
    args = sys.argv[1:]
    hoy = dt.datetime.now(dt.timezone(dt.timedelta(hours=-6))).date().isoformat()  # CDMX (sin horario de verano)
    arts, bad = [], 0
    for f in sorted(os.listdir(CONTENT)) if os.path.isdir(CONTENT) else []:
        if not f.endswith('.md') or f.startswith('_'):
            continue
        a = parse(os.path.join(CONTENT, f))
        e = check(a, b)
        if a.get('slug') and f != a['slug'] + '.md':
            e.append(f'el archivo debe llamarse {a["slug"]}.md')
        for x in e:
            print(f'  {f}: {x}')
        bad += bool(e)
        arts.append((a, e))
    if '--check' in args:
        print(f'{len(arts)} artículos, {bad} con problemas')
        sys.exit(1 if bad else 0)
    c = chrome(b)
    if '--preview' in args:
        d = os.path.abspath(args[args.index('--preview') + 1])
        if d.startswith(ROOT):
            sys.exit('--preview debe escribir FUERA del repo (los borradores no se despliegan)')
        os.makedirs(d, exist_ok=True)
        for a, _ in arts:
            open(os.path.join(d, a['slug'] + '.html'), 'w', encoding='utf-8').write(render_article(b, c, a, b['site'] + '/', preview=True))
        print(f'{len(arts)} vistas previas en {d}')
        return
    pub = sorted([a for a, e in arts if not e and a['estado'] == 'aprobado' and a['fecha'] <= hoy],
                 key=lambda a: a['fecha'], reverse=True)
    out = os.path.join(ROOT, 'blog')
    os.makedirs(out, exist_ok=True)
    keep = {a['slug'] + '.html' for a in pub} | ({'index.html'} if pub else set())
    for f in os.listdir(out):
        if f.endswith('.html') and f not in keep:
            os.remove(os.path.join(out, f))
    for a in pub:
        open(os.path.join(out, a['slug'] + '.html'), 'w', encoding='utf-8').write(render_article(b, c, a, '/'))
    if pub:
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(render_hub(b, c, pub, '/'))
    elif not os.listdir(out):
        os.rmdir(out)
    sitemap(b, pub)
    llms(b, pub)
    print(f'{len(pub)} publicados, {len(arts) - len(pub)} sin publicar (borrador, fecha futura o con problemas)')


if __name__ == '__main__':
    main()
