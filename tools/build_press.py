#!/usr/bin/env python3
"""Genera el press kit: /prensa/ (ES), /en/press/ (EN) y los PDF de una página.
Lee editar/*.csv y editar/bio.txt. Uso: python3 tools/build_press.py"""
import csv, datetime, html, io, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
Y = datetime.date.today().year
E = lambda s: html.escape(str(s), quote=False)
EA = lambda s: html.escape(str(s), quote=True)
SITE = 'https://martinlaportilla.com'
EMAIL = 'info@martinlaportilla.com'
IG = 'https://www.instagram.com/martinlaportilla/'
YT = 'https://www.youtube.com/@martinchococo'


def rows(name):
    t = (ROOT / 'editar' / name).read_text(encoding='utf-8-sig')
    return [{(k or '').strip().lower(): (v or '').strip() for k, v in r.items()} for r in csv.DictReader(io.StringIO(t))]


def read_bio():
    out, lang, buf = {}, None, []

    def flush():
        if lang:
            out[lang] = [re.sub(r'\s*\n\s*', ' ', p).strip() for p in re.split(r'\n\s*\n', '\n'.join(buf)) if p.strip()]
    for line in (ROOT / 'editar/bio.txt').read_text(encoding='utf-8-sig').splitlines():
        m = re.match(r'^\s*\[([a-z]{2})\]\s*$', line, re.I)
        if m:
            flush(); lang, buf = m.group(1).lower(), []; continue
        if re.match(r'^\s*#', line):
            continue
        buf.append(line)
    flush()
    return out


BIO, PROJ, VIDEOS, GEAR, TRACKS = read_bio(), rows('proyectos.csv'), rows('videos.csv'), rows('equipo.csv'), rows('musica.csv')


def yt_id(u):
    m = re.search(r'(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{6,})', u or '')
    return m.group(1) if m else ''


def size_kb(path):
    return round((ROOT / path).stat().st_size / 1024)


def dims(path):
    from PIL import Image
    return Image.open(ROOT / path).size


# ---------------------------------------------------------------- textos
T = {
 'es': dict(
  lang='es', slug='prensa', other='en', other_url='/en/press/', home='/', home_label='Inicio', press='Dossier de prensa',
  title='Dossier de prensa · Martín Laportilla, bajista profesional',
  desc='Dossier de prensa de Martín Laportilla, bajista profesional argentino afincado en España: biografía, créditos, proyectos, vídeos, equipo, fotos y contacto.',
  eyebrow='Dossier de prensa', sub='Bajista profesional · Jazz, soul, pop, música brasileña y latina',
  pdf='Descargar PDF (1 página)', pdf_file='/prensa/Martin-Laportilla-Dossier-ES.pdf', photos_btn='Fotos', contact_btn='Contacto',
  facts=[('Desde 1999', 'Afincado en España'), ('30+ años', 'Sobre el escenario y en el estudio'), ('40+ discos', 'Créditos de grabación'), ("D'Addario", 'Artista oficial')],
  h_bio='Biografía', h_short='Biografía corta', copy='Copiar', copied='Copiado', h_full='Biografía completa',
  short=("Martín Laportilla es un bajista argentino afincado en España desde 1999. Con más de 30 años sobre los escenarios y en el estudio y créditos en más de 40 discos, "
         "transita el jazz, el soul, el pop, la música brasileña y los ritmos latinos. Ha tocado y grabado con artistas como Saulo Fernandes, Paquito D'Rivera y Rita Payés, "
         "es artista oficial de D'Addario y en 2026 estrenó Portrait of Jaco, su proyecto propio dedicado a la música de Jaco Pastorius."),
  h_cred='Colaboraciones', cred=[('Ha tocado con', ['Saulo Fernandes', 'Margareth Menezes', 'Paula Lima', 'Jair Oliveira', 'Gabriel Grossi', 'Aca Seca Trío', 'Andrés Beeuwsaert', 'Munir Hossn', 'Nella Rojas']),
                               ('Ha grabado con', ["Paquito D'Rivera", 'Bobby Shew', 'Luis Salinas', 'Perico Sambeat']),
                               ('En la escena española', ['Silvia Pérez Cruz', 'Rita Payés', 'Marco Mezquida', 'Juan Gómez «Chicuelo»', 'José Reinoso', 'Albert Bover', 'Ernesto Aurignac', 'Raynald Colom'])],
  h_proj='Proyectos', h_jaco='Portrait of Jaco',
  jaco='Proyecto propio de Martín, estrenado en 2026 y dedicado a la música de Jaco Pastorius. Con Lluc Casares, Antonio Mazzei, David Xirgu y Juan Berbín.',
  h_music='Música', h_watch='Vídeos', h_listen='Más temas', h_gear='Equipo', gear_note="Martín es artista oficial de D'Addario y está abierto a colaborar con constructores de instrumentos, amplificadores y pedales.",
  h_photos='Fotos', photos_note='Descarga las fotos en alta resolución para prensa y promoción.', dl='Descargar', hires='Alta resolución', webres='Resolución web',
  h_contact='Contacto', contact_note='Contratación, prensa, endorsements y colaboraciones.', web='Web',
  h_services='Servicios', services=[('Grabación remota de bajo', '/grabacion-de-bajo/'), ('Clases de bajo', '/clases-de-bajo/')],
  alt=['Martín Laportilla tocando el bajo al aire libre', 'Martín Laportilla grabando el bajo en estudio', 'Martín Laportilla en directo con Saulo Fernandes junto al mar',
       'Martín Laportilla con Quintero', 'Martín Laportilla tocando el bajo al aire libre'],
  tour_key='gira', style_key='estilo', gear_key='etiqueta', gear_h=('Bajos', 'Sonido'), tracks_label='Escuchar', footer='Todos los derechos reservados.'),
 'en': dict(
  lang='en', slug='press', other='es', other_url='/prensa/', home='/en/', home_label='Home', press='Press kit',
  title='Press kit · Martín Laportilla, professional bass player',
  desc='Press kit for Martín Laportilla, Argentine professional bass player based in Spain: bio, credits, projects, videos, gear, photos and contact.',
  eyebrow='Press kit', sub='Professional bass player · Jazz, soul, pop, Brazilian and Latin music',
  pdf='Download PDF (1 page)', pdf_file='/en/press/Martin-Laportilla-Press-Kit-EN.pdf', photos_btn='Photos', contact_btn='Contact',
  facts=[('Since 1999', 'Based in Spain'), ('30+ years', 'On stage and in the studio'), ('40+ albums', 'Recording credits'), ("D'Addario", 'Official artist')],
  h_bio='Bio', h_short='Short bio', copy='Copy', copied='Copied', h_full='Full bio',
  short=("Martín Laportilla is an Argentine bass player based in Spain since 1999. With more than 30 years on stage and in the studio and credits on over 40 albums, "
         "he moves between jazz, soul, pop, Brazilian music and Latin rhythms. He has performed and recorded with artists such as Saulo Fernandes, Paquito D'Rivera and Rita Payés, "
         "is an official D'Addario artist, and in 2026 launched Portrait of Jaco, his own project devoted to the music of Jaco Pastorius."),
  h_cred='Collaborations', cred=[('Has played with', ['Saulo Fernandes', 'Margareth Menezes', 'Paula Lima', 'Jair Oliveira', 'Gabriel Grossi', 'Aca Seca Trío', 'Andrés Beeuwsaert', 'Munir Hossn', 'Nella Rojas']),
                               ('Has recorded with', ["Paquito D'Rivera", 'Bobby Shew', 'Luis Salinas', 'Perico Sambeat']),
                               ('On the Spanish scene', ['Silvia Pérez Cruz', 'Rita Payés', 'Marco Mezquida', 'Juan Gómez “Chicuelo”', 'José Reinoso', 'Albert Bover', 'Ernesto Aurignac', 'Raynald Colom'])],
  h_proj='Projects', h_jaco='Portrait of Jaco',
  jaco="Martín's own project, launched in 2026 and devoted to the music of Jaco Pastorius. With Lluc Casares, Antonio Mazzei, David Xirgu and Juan Berbín.",
  h_music='Music', h_watch='Watch', h_listen='More tracks', h_gear='Gear', gear_note="Martín is an official D'Addario artist and is open to collaborating with makers of basses, amplifiers and effects.",
  h_photos='Photos', photos_note='Download high-resolution photos for press and promotion.', dl='Download', hires='High resolution', webres='Web resolution',
  h_contact='Contact', contact_note='Bookings, press, endorsements and collaborations.', web='Website',
  h_services='Services', services=[('Remote bass recording', '/en/bass-recording/'), ('Bass lessons', '/clases-de-bajo/')],
  alt=['Martín Laportilla playing bass outdoors', 'Martín Laportilla recording bass in the studio', 'Martín Laportilla live with Saulo Fernandes by the sea',
       'Martín Laportilla with Quintero', 'Martín Laportilla playing bass outdoors'],
  tour_key='gira_en', style_key='estilo_en', gear_key='etiqueta_en', gear_h=('Basses', 'Sound'), tracks_label='Listen', footer='All rights reserved.'),
}

PHOTOS = [  # (archivo grande, vista previa, tipo)
 ('img/prensa/martin-laportilla-exterior.jpg', 'img/prensa/vista-exterior.jpg', 'hi'),
 ('img/prensa/martin-laportilla-studio.jpg', 'img/prensa/vista-estudio.jpg', 'hi'),
 ('img/galeria/foto-saulo.jpg', 'img/galeria/foto-saulo.jpg', 'web'),
 ('img/galeria/foto-quintero.jpg', 'img/galeria/foto-quintero.jpg', 'web'),
]
PHOTO_ALT = {
 'es': ['Martín Laportilla tocando el bajo al aire libre', 'Martín Laportilla grabando el bajo en estudio', 'Martín Laportilla en directo con Saulo Fernandes junto al mar', 'Martín Laportilla con Quintero'],
 'en': ['Martín Laportilla playing bass outdoors', 'Martín Laportilla recording bass in the studio', 'Martín Laportilla live with Saulo Fernandes by the sea', 'Martín Laportilla with Quintero'],
}


def proj_li(t):
    out = []
    for p in PROJ:
        if not p.get('nombre'):
            continue
        est = p.get(t['style_key']) or p.get('estilo', '')
        gira = (p.get(t['tour_key']) or p.get('gira', '')).replace('{Y}', str(Y))
        name = E(p['nombre'])
        if p.get('instagram'):
            name = '<a class="artist" href="%s" target="_blank" rel="noopener">%s</a>' % (EA(p['instagram']), name)
        out.append('<li><div><h3>%s</h3><p>%s</p></div><span class="label">%s</span></li>' % (name, E(est), E(gira)))
    return '\n'.join(out)


def gear_cols(t):
    cols = {'baj': [], 'son': []}
    for g in GEAR:
        if not g.get('modelo'):
            continue
        k = (g.get('columna') or '')[:3].lower()
        if k in cols:
            lab = g.get(t['gear_key']) or g.get('etiqueta', '')
            mod = re.sub(r' (\S+)$', r'&nbsp;\1', E(g['modelo']))
            cols[k].append('<div><dt class="label">%s</dt><dd>%s</dd></div>' % (E(lab), mod))
    return cols


# ---------------------------------------------------------------- página web
CSS_EXTRA = """
/* press kit */
.bar .nav{display:flex;gap:.5rem 1.4rem;list-style:none;margin:0;padding:0;flex-wrap:wrap}
.bar .nav a{font:500 .7rem/1 var(--sans);letter-spacing:.2em;text-transform:uppercase;color:var(--muted);transition:color .2s}
.bar .nav a:hover,.bar .nav a[aria-current]{color:var(--fg)}
.lang a{padding:.3rem .35rem;font:500 .68rem/1 var(--sans);letter-spacing:.14em;color:var(--muted)}
.lang a[aria-current]{color:var(--fg);text-decoration:underline;text-underline-offset:4px;text-decoration-color:var(--accent)}
.lang a:hover{color:var(--fg)}
.pk-hero{padding-block:0 clamp(2.5rem,6vw,4rem);overflow-x:clip;border-top:0}
.pk-cover{display:block;width:100vw;max-width:none;margin:0 calc(50% - 50vw) 2rem;height:min(58vh,34rem);object-fit:cover;object-position:50% 30%}
@media (min-width:721px) and (max-width:1099px){
  .pk-cover{height:auto}
}
@media (min-width:1100px){
  .pk-top{position:relative;display:flex;align-items:center;justify-content:flex-start;width:100vw;margin:0 calc(50% - 50vw);height:clamp(32rem,calc(100svh - 4rem),44vw)}
  .pk-cover{position:absolute;inset:0;width:100%;height:100%;margin:0;object-position:50% 100%}
  .pk-top::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(236,229,216,.8),rgba(236,229,216,.55) 26%,rgba(236,229,216,0) 40%)}
  .pk-top>div{position:relative;z-index:1;width:min(30vw,26rem);margin-left:3vw;margin-bottom:6vh}
  .pk-top .label,.pk-top .pk-sub{color:var(--fg)}
  .pk-top h1{font-size:clamp(3.4rem,5.4vw,5.5rem)}
}
.pk-hero h1{margin:.9rem 0 .7rem;font:italic 500 clamp(3rem,8vw,5.5rem)/.95 var(--serif);letter-spacing:-.015em}
.pk-hero h1 em{display:block;color:var(--accent)}
.pk-sub{margin:0;font:500 .78rem/1.5 var(--sans);letter-spacing:.26em;text-transform:uppercase;color:var(--muted)}
.pk-actions{display:flex;gap:.8rem;flex-wrap:wrap;margin-top:2rem}
.btn.solid{background:var(--fg);color:var(--bg)}
.btn.solid:hover{background:var(--accent);border-color:var(--accent);color:#fff}
.facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;margin-top:3rem;background:var(--line);border:1px solid var(--line);border-radius:.6rem;overflow:hidden}
.facts div{background:var(--bg);padding:1.2rem 1.3rem}
.facts b{display:block;font:500 clamp(1.5rem,3.4vw,2rem)/1.1 var(--serif)}
.facts span{display:block;margin-top:.4rem;font:500 .66rem/1.4 var(--sans);letter-spacing:.18em;text-transform:uppercase;color:var(--muted)}
.pk-short{background:var(--raise);border-radius:.6rem;padding:clamp(1.4rem,4vw,2.2rem);margin-bottom:2.5rem}
.pk-short .row{display:flex;justify-content:space-between;align-items:center;gap:1rem;margin-bottom:1rem}
.pk-short p{margin:0;font:400 clamp(1.15rem,2.6vw,1.4rem)/1.55 var(--serif)}
.pk-copy{background:none;border:1px solid var(--line);border-radius:.4rem;padding:.55rem .9rem;font:500 .66rem/1 var(--sans);letter-spacing:.18em;text-transform:uppercase;color:var(--muted);cursor:pointer;transition:color .2s,border-color .2s}
.pk-copy:hover{color:var(--fg);border-color:var(--fg)}
.pk-full p{max-width:44rem;margin:0 0 1rem}
.cred{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2rem 2.5rem}
.cred ul{list-style:none;margin:.9rem 0 0;padding:0}
.cred li{padding-block:.35rem;border-bottom:1px solid var(--line)}
.jaco{margin-top:2.5rem;padding:1.4rem 0 0;border-top:1px solid var(--line)}
.jaco h3{font-size:1.5rem}.jaco p{max-width:40rem;margin:.5rem 0 0;color:var(--muted)}
.tracklist{list-style:none;margin:2.5rem 0 0;padding:0;border-top:1px solid var(--line)}
.tracklist li{display:flex;justify-content:space-between;gap:1rem;padding-block:.9rem;border-bottom:1px solid var(--line)}
.tracklist a{color:var(--muted);font:500 .68rem/1.4 var(--sans);letter-spacing:.16em;text-transform:uppercase}
.tracklist a:hover{color:var(--accent)}
.pk-players{display:grid;gap:.75rem;max-width:44rem}
.pk-players+.tracklist{max-width:44rem;margin-top:1.5rem}
.pk-photos{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2rem 1.5rem}
.pk-photo img{display:block;width:100%;aspect-ratio:3/2;object-fit:cover;background:var(--raise)}
.pk-photo.tall img{object-position:50% 25%}
.pk-meta{display:flex;justify-content:space-between;align-items:center;gap:1rem;margin-top:.7rem}
.pk-meta span{color:var(--muted);font-size:.85rem}
.pk-links{display:grid;gap:.4rem;margin-top:1.4rem}
.pk-contact{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.5rem 3rem}
.pk-contact dt{margin-bottom:.3rem}.pk-contact dd{margin:0;font:400 1.15rem/1.4 var(--serif)}
.pk-contact a:hover{color:var(--accent)}
#contacto{padding-block:clamp(4.5rem,10vw,7rem)}#contacto .sh{justify-content:flex-start;text-align:left}
.pk-foot{padding-block:2.5rem;border-top:1px solid var(--line);text-align:center}
@media (max-width:720px){
  .facts{grid-template-columns:repeat(2,minmax(0,1fr))}
  .cred,.pk-photos,.pk-contact{grid-template-columns:1fr}
  .bar .nav{display:none}
  .pk-short .row{flex-direction:column;align-items:flex-start}
}
@media print{.bar,.pk-actions,.pk-copy{display:none}}
"""


def build_page(lang):
    t = T[lang]
    src = (ROOT / 'index.html').read_text(encoding='utf-8')
    css = re.search(r'<style>(.*?)</style>', src, re.S).group(1)
    fonts = re.search(r'<link rel="stylesheet" href="https://fonts\.googleapis[^>]+>', src).group(0)
    beacon = re.search(r'<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->', src, re.S).group(0)
    url = SITE + t['other_url'].replace(t['other_url'], '/%s/' % ('prensa' if lang == 'es' else 'en/press'))
    es_url, en_url = SITE + '/prensa/', SITE + '/en/press/'
    og_img = SITE + '/img/og.jpg'
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "name": t['title'], "url": url, "inLanguage": lang,
          "mainEntity": {"@type": "Person", "name": "Martín Laportilla", "url": SITE + ('/' if lang == 'es' else '/en/'),
                         "jobTitle": 'Bajista' if lang == 'es' else 'Bass player', "image": og_img,
                         "email": EMAIL, "sameAs": [IG, YT]}}

    facts = ''.join('<div><b>%s</b><span>%s</span></div>' % (E(a), E(b)) for a, b in t['facts'])
    full = '\n'.join('<p%s>%s</p>' % (' class="lead"' if i == 0 else '', E(p)) for i, p in enumerate(BIO[lang]))
    cred = ''.join('<div><h3 class="label">%s</h3><ul>%s</ul></div>' % (E(h), ''.join('<li>%s</li>' % E(n) for n in names)) for h, names in t['cred'])
    vids = [v for v in VIDEOS if yt_id(v.get('youtube'))]
    videos = ''.join(
        '<a class="video" href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener" data-yt="%s"><div class="thumb" style="background-image:%surl(\'https://i.ytimg.com/vi/%s/hqdefault.jpg\'),linear-gradient(135deg,#d9cfbd,#c9bca6);background-size:cover;background-position:center"><i aria-hidden="true">▶</i></div><h3>%s</h3></a>'
        % (yt_id(v['youtube']), yt_id(v['youtube']), ("url('https://i.ytimg.com/vi/%s/maxresdefault.jpg')," % yt_id(v['youtube'])) if i == 0 else '', yt_id(v['youtube']), E(v['titulo'])) for i, v in enumerate(vids))
    tracks, players = '', ''
    for m in TRACKS:
        sp, ap = m.get('spotify', ''), m.get('apple', '')
        sm = re.search(r'open\.spotify\.com/(?:intl-[a-z]+/)?(track|album|playlist)/([A-Za-z0-9]+)', sp)
        ap_embed = re.sub(r'^https?://(embed\.)?music\.apple\.com/', 'https://embed.music.apple.com/', ap) if 'music.apple.com/' in ap else ''
        if m.get('epk', '').lower() in ('si', 'sí', 'yes', 'x') and (sm or ap_embed):
            if sm:
                players += ('<iframe class="pl" data-p="spotify" title="%s – Spotify" src="https://open.spotify.com/embed/%s/%s?utm_source=generator" height="152" '
                            'allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy"></iframe>\n') % (EA(m['titulo']), sm.group(1), sm.group(2))
            if ap_embed:
                players += ('<iframe class="pl" data-p="apple" title="%s – Apple Music" data-src="%s" height="175" allow="autoplay *; encrypted-media *; fullscreen *; clipboard-write" '
                            'sandbox="allow-forms allow-popups allow-same-origin allow-scripts allow-storage-access-by-user-activation allow-top-navigation-by-user-activation" hidden></iframe>\n') % (EA(m['titulo']), EA(ap_embed))
            continue
        links = []
        if sp:
            links.append('<a href="%s" target="_blank" rel="noopener">Spotify</a>' % EA(sp))
        if ap:
            links.append('<a href="%s" target="_blank" rel="noopener">Apple Music</a>' % EA(ap))
        if links:
            tracks += '<li><span>%s</span><span>%s</span></li>' % (E(m['titulo']), ' &nbsp;·&nbsp; '.join(links))
    lb = re.search(r'<div class="lb" id="lb" hidden>.*?</div>', src, re.S).group(0)
    yt_js = next(x for x in re.findall(r'<script>.*?</script>', src, re.S) if ".video[data-yt]" in x)
    lb_js = next(x for x in re.findall(r'<script>.*?</script>', src, re.S) if "getElementById('lb')" in x)
    if lang == 'en':
        lb = lb.replace('"Cerrar"', '"Close"').replace('"Anterior"', '"Previous"').replace('"Siguiente"', '"Next"')
    g = gear_cols(t)
    photos = ''
    for i, (big, prev, kind) in enumerate(PHOTOS):
        w, h = dims(big)
        label = t['hires'] if kind == 'hi' else t['webres']
        tall = ' tall' if h > w else ''
        photos += ('<figure class="pk-photo%s" style="margin:0"><a class="ph" href="/%s"><img src="/%s" alt="%s" loading="lazy"></a>'
                   '<figcaption class="pk-meta"><span>%s · %d×%d px · %.1f MB</span><a class="btn small" href="/%s" download>%s</a></figcaption></figure>'
                   % (tall, big, prev, EA(PHOTO_ALT[lang][i]), label, w, h, (ROOT / big).stat().st_size / 1048576, big, t['dl']))
    services = ''.join('<a class="btn small" href="%s">%s</a> ' % (u, E(n)) for n, u in t['services'])

    page = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(t['title'])}</title>
<meta name="description" content="{EA(t['desc'])}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/favicon-96.png" sizes="96x96" type="image/png">
<link rel="shortcut icon" href="/favicon.ico">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="es" href="{es_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{es_url}">
<meta name="theme-color" content="#2a2620">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Martín Laportilla">
<meta property="og:title" content="{EA(t['title'])}">
<meta property="og:description" content="{EA(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="{'es_ES' if lang == 'es' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
<style>{css}{CSS_EXTRA}</style>
</head>
<body>
<header class="bar">
  <div class="wrap">
    <a class="logo" href="{t['home']}" aria-label="Martín Laportilla, {t['home_label'].lower()}"><span class="logo-mono" aria-hidden="true">M<em>L</em></span><span class="logo-name" aria-hidden="true">Martín <em>Laportilla</em></span></a>
    <ul class="nav">
      <li><a href="{t['home']}">{E(t['home_label'])}</a></li>
      <li><a href="#musica">{E(t['h_music'])}</a></li>
      <li><a href="#bio">{E(t['h_bio'])}</a></li>
      <li><a href="#fotos">{E(t['h_photos'])}</a></li>
      <li><a href="#contacto">{E(t['h_contact'])}</a></li>
    </ul>
    <div class="lang" role="group" aria-label="Idioma / Language">
      <a href="/prensa/" data-lang="es" hreflang="es"{' aria-current="page"' if lang == 'es' else ''}>ES</a><a href="/en/press/" data-lang="en" hreflang="en"{' aria-current="page"' if lang == 'en' else ''}>EN</a>
    </div>
  </div>
</header>

<main>
<section class="pk-hero">
  <div class="wrap">
    <div class="pk-top">
    <picture><source media="(min-width:721px)" srcset="/img/prensa/martin-laportilla-portada-ancha.jpg" width="3200" height="1412"><img class="pk-cover" src="/img/prensa/martin-laportilla-exterior-web.jpg" alt="{EA(PHOTO_ALT[lang][0])}" width="2400" height="1602" fetchpriority="high"></picture>
    <div>
    <span class="label">{E(t['eyebrow'])}</span>
    <h1>Martín <em>Laportilla</em></h1>
    <p class="pk-sub">{E(t['sub'])}</p>
    <div class="pk-actions">
      <a class="btn solid" href="{t['pdf_file']}" download>{E(t['pdf'])}</a>
      <a class="btn" href="#fotos">{E(t['photos_btn'])}</a>
      <a class="btn" href="#contacto">{E(t['contact_btn'])}</a>
    </div>
    </div>
    </div>
    <div class="facts">{facts}</div>
  </div>
</section>

<section id="musica">
  <div class="wrap">
    <div class="sh"><h2>{E(t['h_music'])}</h2></div>
    <div class="player">
      <div class="player-tabs" role="tablist">
        <button type="button" role="tab" data-p="spotify" aria-selected="true">Spotify</button>
        <button type="button" role="tab" data-p="apple" aria-selected="false">Apple Music</button>
      </div>
      <div class="pk-players">
{players}      </div>
      <ul class="tracklist" aria-label="{EA(t['h_listen'])}">{tracks}</ul>
    </div>
  </div>
</section>

<section id="videos">
  <div class="wrap">
    <div class="sh"><h2>{E(t['h_watch'])}</h2></div>
    <div class="videos">{videos}</div>
  </div>
</section>

<section id="bio">
  <div class="wrap">
    <div class="sh"><h2>{E(t['h_bio'])}</h2></div>
    <div class="pk-short">
      <div class="row"><span class="label">{E(t['h_short'])}</span><button class="pk-copy" type="button" data-ok="{EA(t['copied'])}">{E(t['copy'])}</button></div>
      <p id="short-bio">{E(t['short'])}</p>
    </div>
    <h3 class="label" style="margin-bottom:1.2rem">{E(t['h_full'])}</h3>
    <div class="pk-full">
{full}
    </div>
  </div>
</section>

<section id="colaboraciones">
  <div class="wrap">
    <div class="sh"><h2>{E(t['h_cred'])}</h2></div>
    <div class="cred">{cred}</div>
  </div>
</section>

<section id="proyectos">
  <div class="wrap">
    <div class="sh"><h2>{E(t['h_proj'])}</h2></div>
    <ul class="projects">
{proj_li(t)}
    </ul>
    <div class="jaco"><h3>{E(t['h_jaco'])}</h3><p>{E(t['jaco'])}</p></div>
  </div>
</section>

<section id="equipo">
  <div class="wrap">
    <div class="sh"><h2>{E(t['h_gear'])}</h2></div>
    <div class="gear">
      <div class="gear-col"><h3 class="label" style="margin-bottom:1rem">{E(t['gear_h'][0])}</h3><dl>{''.join(g['baj'])}</dl></div>
      <div class="gear-col"><h3 class="label" style="margin-bottom:1rem">{E(t['gear_h'][1])}</h3><dl>{''.join(g['son'])}</dl></div>
    </div>
    <p class="note">{E(t['gear_note'])}</p>
  </div>
</section>

<section id="fotos">
  <div class="wrap">
    <div class="sh"><h2>{E(t['h_photos'])}</h2></div>
    <p class="note" style="margin:-1rem 0 2rem">{E(t['photos_note'])}</p>
    <div class="pk-photos">{photos}</div>
  </div>
</section>

<section id="contacto">
  <div class="wrap">
    <div class="sh"><h2>{E(t['h_contact'])}</h2></div>
    <p style="margin:0 0 2rem;color:var(--muted)">{E(t['contact_note'])}</p>
    <dl class="pk-contact">
      <div><dt class="label">Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
      <div><dt class="label">{E(t['web'])}</dt><dd><a href="{SITE}{t['home']}">martinlaportilla.com</a></dd></div>
      <div><dt class="label">Instagram</dt><dd><a href="{IG}" target="_blank" rel="noopener">@martinlaportilla</a></dd></div>
      <div><dt class="label">YouTube</dt><dd><a href="{YT}" target="_blank" rel="noopener">@martinchococo</a></dd></div>
    </dl>
    <div class="pk-links"><span class="label">{E(t['h_services'])}</span><div>{services}</div></div>
  </div>
</section>
</main>

<footer class="pk-foot"><span class="label">© {Y} Martín Laportilla</span></footer>

<script>
(function(){{
  document.querySelectorAll('.lang a').forEach(function(a){{ a.addEventListener('click', function(){{ try {{ localStorage.setItem('lang', a.dataset.lang); }} catch(e) {{}} }}); }});
  var bar = document.querySelector('.bar'), h1 = document.querySelector('.pk-hero h1');
  function check(){{ bar.classList.toggle('scrolled', h1.getBoundingClientRect().bottom < bar.offsetHeight + 8); }}
  window.addEventListener('scroll', check, {{passive: true}});
  window.addEventListener('resize', check);
  check();
  var tabs = document.querySelectorAll('.player-tabs button');
  function sel(p){{
    tabs.forEach(function(t){{ t.setAttribute('aria-selected', t.dataset.p === p ? 'true' : 'false'); }});
    document.querySelectorAll('.pl').forEach(function(f){{ var on = f.dataset.p === p; if (on && f.dataset.src && !f.src) f.src = f.dataset.src; f.hidden = !on; }});
    try {{ localStorage.setItem('player', p); }} catch(e) {{}}
  }}
  tabs.forEach(function(t){{ t.addEventListener('click', function(){{ sel(t.dataset.p); }}); }});
  try {{ if (localStorage.getItem('player') === 'apple') sel('apple'); }} catch(e) {{}}
  var b = document.querySelector('.pk-copy'), p = document.getElementById('short-bio');
  if (b && p) b.addEventListener('click', function(){{
    var done = function(){{ var o = b.textContent; b.textContent = b.dataset.ok; setTimeout(function(){{ b.textContent = o; }}, 1800); }};
    if (navigator.clipboard) navigator.clipboard.writeText(p.textContent).then(done, function(){{}});
  }});
}})();
</script>
{lb}
{yt_js}
{lb_js}
{beacon}
</body>
</html>
'''
    out = ROOT / ('prensa' if lang == 'es' else 'en/press')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(page, encoding='utf-8')
    return out / 'index.html'


# ---------------------------------------------------------------- PDF de una página
def font_face():
    f = ROOT / 'tools/fonts'
    faces = []
    for w in (400, 500, 600):
        for st in ('normal', 'italic'):
            p = f / f'fraunces-latin-{w}-{st}.woff2'
            if p.exists():
                faces.append(f"@font-face{{font-family:'Fraunces';font-weight:{w};font-style:{st};src:url('{p.as_uri()}')}}")
        p = f / f'work-sans-latin-{w}-normal.woff2'
        if p.exists():
            faces.append(f"@font-face{{font-family:'Work Sans';font-weight:{w};font-style:normal;src:url('{p.as_uri()}')}}")
    return '\n'.join(faces)


def qr_uri(url):
    import qrcode, base64
    q = qrcode.QRCode(border=1, box_size=10, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url); q.make(fit=True)
    im = q.make_image(fill_color='#2a2620', back_color='#ece5d8')
    buf = io.BytesIO(); im.save(buf, format='PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def pdf_html(lang):
    t = T[lang]
    facts = ''.join('<div><b>%s</b><span>%s</span></div>' % (E(a), E(b)) for a, b in t['facts'])
    cred = ''.join('<p><b>%s</b> %s</p>' % (E(h), E(' · '.join(n))) for h, n in t['cred'])
    proj = ''
    for p in PROJ:
        if not p.get('nombre'):
            continue
        est = p.get(t['style_key']) or p.get('estilo', '')
        gira = (p.get(t['tour_key']) or p.get('gira', '')).replace('{Y}', str(Y))
        proj += '<li><b>%s</b><span>%s</span> <i>%s</i></li>' % (E(p['nombre']), E(est), E(gira))
    g = gear_cols(t)
    strip = lambda items: ''.join(re.sub(r'<dt class="label">(.*?)</dt><dd>(.*?)</dd>', r'<li><span>\1</span> \2</li>', x) for x in items)
    gear = strip(g['baj']) + strip(g['son'])
    photo = (ROOT / 'img/prensa/vista-exterior.jpg').as_uri()
    jaco_t = T[lang]
    v0 = next((v for v in VIDEOS if yt_id(v.get('youtube'))), None)
    vid_html = ('<div class="sect vid"><h2>%s</h2><p><a href="https://youtu.be/%s">▶ %s</a><br><span>youtu.be/%s</span></p></div>' % ('Vídeo' if lang == 'es' else 'Video', yt_id(v0['youtube']), E(v0['titulo']), yt_id(v0['youtube']))) if v0 else ''
    listen = ''.join('<li><span>%s</span><em>%s</em></li>' % (E(m['titulo']), ' · '.join('<a href="%s">%s</a>' % (EA(m[k]), n) for k, n in (('spotify', 'Spotify'), ('apple', 'Apple Music')) if m.get(k)))
                     for m in TRACKS if m.get('epk', '').lower() in ('si', 'sí', 'yes', 'x'))
    page_url = SITE + ('/prensa/' if lang == 'es' else '/en/press/')
    qr = qr_uri(page_url)
    qr_label = 'Dossier completo, vídeos y fotos' if lang == 'es' else 'Full press kit, videos and photos'
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{E(t['title'])}</title><style>
{font_face()}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0}}
body{{width:210mm;height:297mm;overflow:hidden;background:#ece5d8;color:#2a2620;font:400 8.6pt/1.45 'Work Sans',sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.photo{{height:44mm;background:url('{photo}') 50% 10%/cover}}
.in{{padding:7mm 14mm 0}}
.top{{display:flex;justify-content:space-between;align-items:flex-end;gap:8mm}}
.eyebrow{{font:500 7pt/1 'Work Sans';letter-spacing:.26em;text-transform:uppercase;color:#6f6758}}
h1{{margin:2.5mm 0 1.5mm;font:italic 500 30pt/.95 'Fraunces',serif;letter-spacing:-.01em}}
h1 em{{display:block;color:#5f6b3a}}
.sub{{font:500 6.8pt/1.5 'Work Sans';letter-spacing:.2em;text-transform:uppercase;color:#6f6758;max-width:78mm;text-align:right}}
.facts{{display:grid;grid-template-columns:repeat(4,1fr);gap:0;margin:4.5mm 0 4.5mm;border-block:.3mm solid #d3c8b5}}
.facts div{{padding:3mm 3mm 3mm 0}}
.facts b{{display:block;font:500 13pt/1.1 'Fraunces',serif}}
.facts span{{display:block;margin-top:1mm;font:500 6pt/1.3 'Work Sans';letter-spacing:.14em;text-transform:uppercase;color:#6f6758}}
.cols{{display:grid;grid-template-columns:1.18fr 1fr;gap:9mm}}
h2{{margin:0 0 2mm;font:500 6.6pt/1 'Work Sans';letter-spacing:.22em;text-transform:uppercase;color:#6f6758}}
.sect{{margin-bottom:3.4mm}}
.lead{{margin:0 0 3mm;font:400 10.3pt/1.5 'Fraunces',serif}}
.cred p{{margin:0 0 1.6mm;font-size:8pt;line-height:1.45}}
.cred b{{display:block;font:600 6.4pt/1.5 'Work Sans';letter-spacing:.14em;text-transform:uppercase;color:#5f6b3a}}
ul{{list-style:none;margin:0;padding:0}}
.proj li{{padding:.8mm 0;border-bottom:.2mm solid #d3c8b5;line-height:1.3}}
.proj b{{display:block;font:500 9pt/1.2 'Fraunces',serif}}
.proj span{{color:#5f6b3a;font:500 5.9pt/1.4 'Work Sans';letter-spacing:.1em;text-transform:uppercase}}
.proj i{{font-style:normal;color:#6f6758;font-size:6.6pt}}
.gear li{{padding:.7mm 0;border-bottom:.2mm solid #d3c8b5;font-size:7.4pt;line-height:1.3}}
.gear li span{{display:inline-block;min-width:19mm;font:500 6pt/1.4 'Work Sans';letter-spacing:.12em;text-transform:uppercase;color:#6f6758}}
.listen li{{display:flex;justify-content:space-between;gap:3mm;font-size:7pt;padding:.5mm 0}}.listen li span{{font:400 8.4pt/1.3 'Fraunces',serif}}.listen{{margin-top:4mm}}.listen em{{font-style:normal}}.listen a{{color:#5f6b3a;text-decoration:none}}
.vid p{{margin:0;font:500 8pt/1.45 'Work Sans'}}.vid a{{color:#2a2620;text-decoration:none;font-family:'Fraunces',serif;font-size:9pt}}.vid span{{color:#6f6758;font-size:7pt}}
.jaco{{margin-top:3mm;padding:3mm 3.5mm;background:#e3dacb;border-radius:1.5mm;font-size:7.8pt;line-height:1.45}}
.jaco b{{display:block;font:500 10pt/1.2 'Fraunces',serif;margin-bottom:.8mm}}
.foot{{position:absolute;left:0;right:0;bottom:0;padding:5mm 14mm;align-items:center;background:#2a2620;color:#ece5d8;display:flex;justify-content:space-between;gap:6mm;font:500 7.4pt/1.4 'Work Sans';letter-spacing:.04em}}
.qr{{display:flex;align-items:center;gap:3mm;margin-left:auto}}
.qr img{{width:17mm;height:17mm;border-radius:1mm;display:block}}
.qr span{{max-width:24mm;font:500 6pt/1.4 'Work Sans';letter-spacing:.1em;text-transform:uppercase;color:#d9cba4}}
.foot b{{font:500 6pt/1.4 'Work Sans';letter-spacing:.2em;text-transform:uppercase;color:#d9cba4;display:block}}
</style></head><body>
<div class="photo"></div>
<div class="in">
 <div class="top"><div><div class="eyebrow">{E(t['eyebrow'])}</div><h1>Martín <em>Laportilla</em></h1></div><div class="sub">{E(t['sub'])}</div></div>
 <div class="facts">{facts}</div>
 <div class="cols">
  <div>
   <div class="sect"><h2>{E(t['h_short'])}</h2><p class="lead">{E(t['short'])}</p></div>
   <div class="sect cred"><h2>{E(t['h_cred'])}</h2>{cred}</div>
   <div class="jaco"><b>{E(t['h_jaco'])}</b>{E(t['jaco'])}</div>
   <div class="sect listen"><h2>{E(t['h_music'])}</h2><ul>{listen}</ul></div>
  </div>
  <div>
   <div class="sect"><h2>{E(t['h_proj'])}</h2><ul class="proj">{proj}</ul></div>
   <div class="sect"><h2>{E(t['h_gear'])}</h2><ul class="gear">{gear}</ul><p style="margin:1.6mm 0 0;font-size:6.8pt;line-height:1.4;color:#6f6758">{E(t['gear_note'])}</p></div>
   {vid_html}
  </div>
 </div>
</div>
<div class="foot">
 <div><b>Email</b>{EMAIL}</div>
 <div><b>{E(t['web'])}</b>martinlaportilla.com{'/en/' if lang == 'en' else ''}</div>
 <div><b>Instagram</b>@martinlaportilla</div>
 <div><b>YouTube</b>@martinchococo</div>
 <div class="qr"><img src="{qr}" alt=""><span>{qr_label}</span></div>
</div>
</body></html>'''


def build_pdfs():
    from playwright.sync_api import sync_playwright
    import tempfile
    targets = {'es': ROOT / 'prensa/Martin-Laportilla-Dossier-ES.pdf', 'en': ROOT / 'en/press/Martin-Laportilla-Press-Kit-EN.pdf'}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for lang, out in targets.items():
            tmp = pathlib.Path(tempfile.mkdtemp()) / 'epk.html'
            tmp.write_text(pdf_html(lang), encoding='utf-8')
            pg = b.new_page()
            pg.goto(tmp.as_uri())
            pg.wait_for_timeout(500)
            pg.evaluate('document.fonts.ready')
            pg.pdf(path=str(out), width='210mm', height='297mm', print_background=True, margin=dict(top='0', right='0', bottom='0', left='0'), prefer_css_page_size=True)
            pg.close()
            print('PDF', out.relative_to(ROOT), round(out.stat().st_size / 1024), 'KB')
        b.close()


if __name__ == '__main__':
    for l in ('es', 'en'):
        print('página', build_page(l).relative_to(ROOT))
    build_pdfs()
