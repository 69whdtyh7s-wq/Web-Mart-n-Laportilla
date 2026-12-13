#!/usr/bin/env python3
"""Genera en/index.html (versión inglesa estática) a partir de index.html,
editar/*.csv y editar/bio.txt. Uso: python3 tools/build_en.py"""
import csv, html, io, json, re, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'index.html').read_text(encoding='utf-8')
Y = datetime.date.today().year
E = lambda s: html.escape(s, quote=False)
EA = lambda s: html.escape(s, quote=True)

def rep(pattern, new, s, count=1, flags=0):
    out, n = re.subn(pattern, lambda m: new, s, count=count, flags=flags)
    assert n >= 1, pattern
    return out

# ---------- diccionario (con los textos editables de editar/textos-portada-servicios.txt)
d = json.loads(re.search(r'var DICT = (\{.*?\});\s*\n', src, re.S).group(1))
EN = dict(d['en'])
key = None
for line in (ROOT / 'editar/textos-portada-servicios.txt').read_text(encoding='utf-8-sig').splitlines():
    if re.match(r'^\s*#', line): continue
    m = re.match(r'^\s*\[([^\]]+)\]\s*$', line)
    if m: key = m.group(1).strip(); continue
    m = re.match(r'^\s*en\s*:\s*(.*)$', line)
    if key and m and m.group(1).strip(): EN[key] = m.group(1).strip()

def txt(k):
    v = EN[k]
    return v.replace('{Y}', str(Y)) if isinstance(v, str) else v

# ---------- textos con data-i18n
missing = []
def i18n(m):
    k = m.group('k')
    if k not in EN: missing.append(k); return m.group(0)
    return m.group(1) + E(txt(k)) + m.group(5)
out = re.sub(r'(<(?P<tag>[a-z0-9]+)\b[^>]*\bdata-i18n="(?P<k>[^"]+)"[^>]*>)(?P<inner>[^<]*)(</(?P=tag)>)', i18n, src)
assert not missing, missing

# ---------- cabecera
TITLE = 'Martín Laportilla · Session & live bass player, remote recording'
DESC = ('Session and live bass player based in Spain. Remote bass recording for productions worldwide, tours and '
        'studio work. Jazz, Brazilian music, Latin, pop and soul.')
SHORT = 'Argentine bass player based in Spain. Jazz, soul, pop, Brazilian music and Latin rhythms.'
out = out.replace('<html lang="es">', '<html lang="en">', 1)
out = rep(r'<title>.*?</title>', '<title>%s</title>' % TITLE, out)
out = rep(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % EA(DESC), out)
out = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n', '', out)
out = rep(r'<link rel="canonical" href="[^"]*">',
          '<link rel="canonical" href="https://martinlaportilla.com/en/">\n'
          '<link rel="alternate" hreflang="es" href="https://martinlaportilla.com/">\n'
          '<link rel="alternate" hreflang="en" href="https://martinlaportilla.com/en/">\n'
          '<link rel="alternate" hreflang="x-default" href="https://martinlaportilla.com/">', out)
out = rep(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % TITLE, out)
out = rep(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % EA(SHORT), out)
out = rep(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="https://martinlaportilla.com/en/">', out)
out = rep(r'<meta property="og:image:alt" content="[^"]*">', '<meta property="og:image:alt" content="Martín Laportilla recording bass in the studio">', out)
out = rep(r'<meta property="og:locale" content="[^"]*">', '<meta property="og:locale" content="en_US">\n<meta property="og:locale:alternate" content="es_ES">', out)
out = rep(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % TITLE, out)
out = rep(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="%s">' % EA(SHORT), out)
ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', out, re.S)
j = json.loads(ld.group(1))
j.update({'url': 'https://martinlaportilla.com/en/', 'jobTitle': 'Bass player', 'description': SHORT,
          'homeLocation': {'@type': 'Place', 'name': 'Spain'},
          'knowsAbout': ['Electric bass', 'Jazz', 'Brazilian music', 'Pop', 'Soul'], 'inLanguage': 'en'})
out = out.replace(ld.group(1), json.dumps(j, ensure_ascii=False))

# ---------- la página inglesa no redirige a sí misma (evita bucle de recarga)
out = re.sub(r"<script>try \{ if \(location\.pathname === '/'.*?</script>\n", '', out, count=1, flags=re.S)
assert "location.replace('/en/')" not in out

# ---------- rutas absolutas (la página vive en /en/)
out = re.sub(r'(\b(?:src|href)=")(?![a-z]+:|/|#|mailto:|tel:)([^"]+")', r'\1/\2', out)
out = re.sub(r"(?<![/\w.-])editar/", "/editar/", out)
out = re.sub(r"(?<![/\w.-])img/galeria/", "/img/galeria/", out)
out = out.replace('"/clases-de-bajo/"', '"/clases-de-bajo/"')
out = out.replace('href="/grabacion-de-bajo/"', 'href="/en/bass-recording/"')
out = out.replace('href="/prensa/"', 'href="/en/press/"')

# ---------- idioma fijo en inglés; los otros idiomas llevan a la web principal
out = out.replace('window.i18n = { lang: pick(),', "window.i18n = { lang: 'en',", 1)
old = "document.querySelectorAll('.lang button').forEach(function(b){ b.addEventListener('click', function(){ window.i18n.set(b.dataset.lang); }); });"
assert old in out
out = out.replace(old, "document.querySelectorAll('.lang button').forEach(function(b){ b.addEventListener('click', function(){ var l = b.dataset.lang; if (l === 'en') return; try { localStorage.setItem('lang', l); } catch(e) {} location.href = '/'; }); });")
out = out.replace('aria-label="Martín Laportilla, inicio"', 'aria-label="Martín Laportilla, home"')
out = out.replace('alt="Martín Laportilla grabando el bajo en estudio"', 'alt="Martín Laportilla recording bass in the studio"')

# ---------- galería: textos alternativos en inglés (columna descripcion_en de galeria.csv)
rows = list(csv.DictReader(io.StringIO((ROOT / 'editar/galeria.csv').read_text(encoding='utf-8-sig'))))
for r in rows:
    if r.get('descripcion_en'):
        out = out.replace('alt="%s"' % EA(r['descripcion']), 'alt="%s"' % EA(r['descripcion_en']))
out = out.replace("esc(g.descripcion)", "esc(g.descripcion_en || g.descripcion)")
out = out.replace("'|' + g.descripcion;", "'|' + (g.descripcion_en || g.descripcion);")

# ---------- biografía
bio, lang, buf = {}, None, []
def flush():
    if lang: bio[lang] = [re.sub(r'\s*\n\s*', ' ', p).strip() for p in re.split(r'\n\s*\n', '\n'.join(buf)) if p.strip()]
for line in (ROOT / 'editar/bio.txt').read_text(encoding='utf-8-sig').splitlines():
    m = re.match(r'^\s*\[([a-z]{2})\]\s*$', line, re.I)
    if m: flush(); lang, buf = m.group(1).lower(), []; continue
    if re.match(r'^\s*#', line): continue
    buf.append(line)
flush()
paras = bio['en']
html_bio = '\n'.join('        <p%s>%s</p>' % (' class="lead"' if i == 0 else '', E(p)) for i, p in enumerate(paras))
out = rep(r'(<div class="bio">\s*<div>\n).*?(\n      </div>\n    </div>)', html_bio, out, flags=re.S) if False else out
m = re.search(r'(<div class="bio">\s*<div>)(.*?)(</div>\s*</div>\s*</div>\s*</section>)', out, re.S)
out = out[:m.start(2)] + '\n' + html_bio + '\n      ' + out[m.end(2):]

# ---------- proyectos
prow = list(csv.DictReader(io.StringIO((ROOT / 'editar/proyectos.csv').read_text(encoding='utf-8-sig'))))
li = []
for p in prow:
    if not p.get('nombre'): continue
    est = p.get('estilo_en') or p['estilo']
    gira = (p.get('gira_en') or p.get('gira') or '').replace('{Y}', str(Y))
    name = E(p['nombre'])
    if p.get('instagram'): name = '<a class="artist" href="%s" target="_blank" rel="noopener">%s</a>' % (EA(p['instagram']), name)
    li.append('      <li><div><h3>%s</h3><p>%s</p></div><span class="label">%s</span></li>' % (name, E(est), E(gira)))
m = re.search(r'(<ul class="projects">)(.*?)(</ul>)', out, re.S)
out = out[:m.start(2)] + '\n' + '\n'.join(li) + '\n    ' + out[m.end(2):]

# ---------- equipo
grow = [g for g in csv.DictReader(io.StringIO((ROOT / 'editar/equipo.csv').read_text(encoding='utf-8-sig'))) if g.get('modelo')]
cols = re.findall(r'(<div class="gear-col">.*?<dl[^>]*>)(.*?)(</dl>)', out, re.S)
assert len(cols) >= 2
for name, c in zip(['baj', 'son'], cols[:2]):
    items = []
    for g in grow:
        if (g.get('columna') or '').strip().lower()[:3] != name: continue
        lab = g.get('etiqueta_en') or g['etiqueta'].strip()
        mod = E(g['modelo'].strip())
        mod = re.sub(r' (\S+)$', r'&nbsp;\1', mod)
        items.append('<div><dt class="label">%s</dt><dd>%s</dd></div>' % (E(lab), mod))
    out = out.replace(c[0] + c[1] + c[2], c[0] + '\n          ' + '\n          '.join(items) + '\n        ' + c[2], 1)

(ROOT / 'en').mkdir(exist_ok=True)
(ROOT / 'en/index.html').write_text(out, encoding='utf-8')
print('en/index.html generado:', len(out), 'bytes')
