"""Builds the site: python3 tools/build.py (standard library only)."""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from strings import S, WEB
from tour import SHOTS, T

BASE = 'https://ugur-oz.github.io/calcubrick-site/'
UPDATED = '2026-12-25'
EMAIL = 'feudigitaleu@gmail.com'
COMPANY = 'ufe digital'
OWNER = 'Ugur Felix Öz'
STREET = 'Kirchstr. 11'
CITY = '86486 Bonstetten'
PLAY_URL = ''     # Google Play link; while empty, pages say "coming soon"
GH = '<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy Statement</a>'

C = json.load(open(os.path.join(HERE, 'content.json'), encoding='utf-8'))
LANGS = C['legal']['langs']
e = lambda s: html.escape(s, quote=True)
path = lambda c: '' if c == 'en' else c + '/'
EX = {'en': ['12\' 6 1/2" + 870 mm + 3.25 m', '15 1/2" - 3/8"', "8' / 3", "12' 6\" * 10'"],
      'ja': ['2間 + 3尺5寸', '2.4 m + 35 cm + 1/2"', '(5.2 m - 120 mm) / 4', '3.6 m * 4.2 m']}
DOT = ['2.4 m + 35 cm + 1/2"', '(5.2 m - 120 mm) / 4', '3.6 m * 4.2 m', '12\' 6 1/2" + 870 mm']
examples = lambda c: EX.get(c) or (DOT if c == 'ko' else [x.replace('.', ',') for x in DOT])

def head(lang, title, desc, url, up, alt='', og='en'):
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{alt}<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/og/{og}.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#15171B">
<link rel="icon" type="image/png" href="{up}assets/icon-48.png">
<link rel="apple-touch-icon" href="{up}assets/icon-180.png">
<link rel="stylesheet" href="{up}assets/site.css">
</head>
'''

def contact(c):
    name = C['legal']['contact'][c]
    country = 'Deutschland' if c == 'de' else 'Germany'
    return f'<p><b>{name}:</b> {COMPANY}, {OWNER}, {STREET}, {CITY}, {country} · <a href="mailto:{EMAIL}">{EMAIL}</a></p>'

imprint_label = lambda c: 'Impressum' if c == 'de' else 'Legal notice (Impressum)'

def footer(c, up):
    p, s = C['pages'][c], S[c]
    langs = ''.join(f'<li><a href="{up}{path(k) or ("./" if not up else "")}" hreflang="{k}" lang="{k}"{" aria-current=page" if k == c else ""}>{n}</a></li>' for k, n in LANGS)
    return f'''<footer class="foot"><div class="wrap">
<ul class="langs">{langs}</ul>
<p class="legal"><a href="{up}privacy.html#{c}">{e(p['privacy'])}</a> <a href="{up}terms.html#{c}">{e(p['terms'])}</a> <a href="mailto:{EMAIL}">{e(s['contact'])}</a> <a href="{up}impressum.html">{imprint_label(c)}</a></p>
<p class="note">{e(p['note'])}</p>
</div></footer>
'''

def ul(items): return '<ul class="list">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'

def home(c):
    p, s = C['pages'][c], S[c]
    up = '' if c == 'en' else '../'
    url = BASE + path(c)
    alt = ''.join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{path(k)}">\n' for k, _ in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{BASE}">\n'
    what_h, what, rows = T[c]
    tour = ''.join(f'''<article class="step"><img src="{up}assets/shots/{c}-{k}.webp" width="540" height="860" loading="lazy" alt="Calcubrick: {e(t)}"><div><h3>{e(t)}</h3><p>{e(txt)}</p>{ul(li)}</div></article>
''' for k, (t, txt, li) in zip(SHOTS, rows))
    ex = examples(c)
    chips = ''.join(f'<button type="button" data-ex="{e(x)}">{e(x.replace("*", "×").replace("/ 3", "÷ 3").replace("/ 4", "÷ 4"))}</button>' for x in ex)
    cta = f'<a class="cta" href="{PLAY_URL}">Google Play</a>' if PLAY_URL else f'<span class="soon">{e(s["soon"])}</span>'
    title = f'Calcubrick: {p["title"]}'
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'MobileApplication', 'name': 'Calcubrick', 'operatingSystem': 'Android',
                     'applicationCategory': 'UtilitiesApplication', 'url': url, 'description': p['short'], 'screenshot': [f'{BASE}assets/shots/{c}-{k}.webp' for k in SHOTS], 'inLanguage': [k for k, _ in LANGS]}, ensure_ascii=False)
    out = head(c, title, p['short'], url, up, alt, c) + f'''<body>
<header class="hero"><div class="wrap">
<div class="bar"><a class="brand" href="./"><img src="{up}assets/icon-180.png" width="36" height="36" alt="">Calcubrick</a>{cta}</div>
<div class="grid">
<div class="say"><h1><span>{e(p['h1'])}</span> {e(p['h2'])}</h1>
<p>{e(p['intro'])}</p>
<ul class="chips">{''.join(f'<li>{e(x)}</li>' for x in p['chips'])}</ul></div>
<div class="calc" data-lang="{c}" data-exact="{e(p['exact'])}" data-err="{e(p['err'])}" data-bad="{e(s['bad'])}">
<label for="x">{e(s['tryit'])}</label>
<input id="x" type="text" value="{e(ex[0])}" autocomplete="off" autocapitalize="off" spellcheck="false">
<output for="x" id="main" aria-live="polite">&nbsp;</output>
<p id="exact">&nbsp;</p>
<ul id="conv"></ul>
<div class="ex">{chips}</div>
</div></div></div>
<figure class="tape"><figcaption class="wrap">{e(s['tape'])}</figcaption><svg id="tape" role="img" aria-label="{e(s['tape'])}" height="92" width="100%"></svg></figure>
</header>
<main>
<section class="wrap what"><h2>{e(what_h)}</h2><p>{e(what)}</p></section>
<section class="wrap tour"><h2>{e(s['tools'])}</h2>
{tour}</section>
<section class="plans"><div class="wrap two">
<div><h2>{e(s['free'])}</h2>{ul(p['free'])}</div>
<div><h2>{e(s['pro'])}</h2><p class="sub">{e(s['prosub'])}</p>{ul(p['pro'])}</div>
</div></section>
<section class="wrap why"><h2>{e(s['why'])}</h2>{ul(p['why'])}<p class="trades">{e(p['trades'])}</p></section>
</main>
{footer(c, up)}<script type="application/ld+json">{ld}</script>
<script src="{up}assets/calc.js"></script>
</body></html>
'''
    d = os.path.join(ROOT, path(c)); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(out)

def legal(kind, title):
    L = C['legal']; parts = []
    for c, n in LANGS:
        t, ps = L[kind][c]; ps = list(ps)
        if kind == 'privacy': ps.insert(6, WEB[c].format(gh=GH))
        parts.append(f'<section id="{c}" lang="{c}"><h2>{t}</h2><p class="date">{n} · {L["updated"][c]}: {UPDATED}</p>' + ''.join(f'<p>{x}</p>' for x in ps) + contact(c) + '</section>')
    other = 'terms' if kind == 'privacy' else 'privacy'
    out = head('en', f'Calcubrick: {title}', f'{title} for the Calcubrick construction calculator app, in 11 languages.', f'{BASE}{kind}.html', '') + f'''<body class="doc">
<header class="hero small"><div class="wrap"><div class="bar"><a class="brand" href="./"><img src="assets/icon-180.png" width="36" height="36" alt="">Calcubrick</a></div>
<h1>{title}</h1><nav aria-label="Language">{''.join(f'<a href="#{c}" lang="{c}">{n}</a>' for c, n in LANGS)}</nav></div></header>
<main class="wrap">{chr(10).join(parts)}</main>
<footer class="foot"><div class="wrap"><p class="legal"><a href="./">Calcubrick</a> <a href="{other}.html">{'Terms of use' if other == 'terms' else 'Privacy policy'}</a> <a href="impressum.html">{imprint_label('en')}</a></p></div></footer>
</body></html>
'''
    open(os.path.join(ROOT, kind + '.html'), 'w', encoding='utf-8', newline='\n').write(out)

def imprint():
    addr = lambda country: f'<p>{COMPANY}<br>{OWNER}<br>{STREET}<br>{CITY}<br>{country}</p>'
    mail = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    out = head('de', 'Calcubrick: Impressum', 'Impressum und Kontakt für die App Calcubrick und diese Website.', BASE + 'impressum.html', '') + f'''<body class="doc">
<header class="hero small"><div class="wrap"><div class="bar"><a class="brand" href="./"><img src="assets/icon-180.png" width="36" height="36" alt="">Calcubrick</a></div>
<h1>Impressum</h1></div></header>
<main class="wrap">
<section lang="de"><h2>Angaben gemäß § 5 DDG</h2>{addr('Deutschland')}<p><b>E-Mail:</b> {mail}</p><p>Dieses Impressum gilt für diese Website und die Android-App Calcubrick.</p></section>
<section lang="en"><h2>Legal notice</h2>{addr('Germany')}<p><b>Email:</b> {mail}</p><p>This notice covers this website and the Calcubrick Android app.</p></section>
</main>
<footer class="foot"><div class="wrap"><p class="legal"><a href="./">Calcubrick</a> <a href="privacy.html#de">Datenschutz</a> <a href="terms.html#de">Nutzungsbedingungen</a></p></div></footer>
</body></html>
'''
    open(os.path.join(ROOT, 'impressum.html'), 'w', encoding='utf-8', newline='\n').write(out)

for c, _ in LANGS: home(c)
imprint()
legal('privacy', 'Privacy policy'); legal('terms', 'Terms of use')
urls = [BASE + path(c) for c, _ in LANGS] + [BASE + 'privacy.html', BASE + 'terms.html', BASE + 'impressum.html']
open(os.path.join(ROOT, 'sitemap.xml'), 'w', newline='\n').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(ROOT, '.nojekyll'), 'w').close()
open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8', newline='\n').write(head('en', 'Calcubrick: page not found', 'Page not found', BASE + '404.html', BASE) + f'<body class="doc"><header class="hero small"><div class="wrap"><div class="bar"><a class="brand" href="{BASE}">Calcubrick</a></div><h1>This page does not exist</h1><p><a href="{BASE}">Go to the home page</a></p></div></header></body></html>\n')
