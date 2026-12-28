#!/usr/bin/env python3
"""Builds the website from the words in this folder. Run: python3 _src/build.py

Words:      strings.json (home, header, footer), pages.json (features, contact, titles), about.<lang>.md
Questions:  faq.json. "2" means question 2 of the home page (q2 and a2 in strings.json).
Pictures:   images.json: the file name and the description (alt) of each picture, for blind visitors and image search.
            An article's "image:" line uses a name from there; the picture needs a .webp and a .jpg (for sharing).
Articles:   news/<address>/{ar,en,fr}.md. A new folder with the three files is a new article.
            After a real change to an article, add "updated: 2027-01-31" under "date:" in ar.md.
For search and AI: robots.txt, sitemap.xml, llms.txt and the JSON-LD blocks are made here from the same words.
Policy:     privacy_body.html. The address /privacy.html must never change (Google Play Console).
Looks:      ../assets/site.css (the theme is the block of colours at the top) and ../assets/site.js
GitHub Pages does not publish this folder, because its name starts with "_".
"""
import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
SITE = 'https://pijom.github.io'
LANGS = ('ar', 'en', 'fr')
NAMES = {'ar': 'العربية', 'en': 'English', 'fr': 'Français'}
BASE = {'ar': '/', 'en': '/en/', 'fr': '/fr/'}
STORE = 'https://play.google.com/store/apps/details?id=com.george.newagbia2020'
EMAIL = 'georgenady.gn@outlook.com'
FACEBOOK = 'https://www.facebook.com/pijomapp/'
MONTHS = {'ar': 'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split(),
          'en': 'January February March April May June July August September October November December'.split(),
          'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()}

S = json.loads((SRC / 'strings.json').read_text('utf-8'))
P = json.loads((SRC / 'pages.json').read_text('utf-8'))
FAQ = [{'q': S['q' + x], 'a': S['a' + x]} if isinstance(x, str) else x for x in json.loads((SRC / 'faq.json').read_text('utf-8'))]
IMAGES = json.loads((SRC / 'images.json').read_text('utf-8'))
HOURS = json.loads((SRC / 'hours.json').read_text('utf-8'))
VERSION = hashlib.md5(b''.join((ROOT / 'assets' / f).read_bytes() for f in ('site.css', 'site.js'))).hexdigest()[:8]
esc = html.escape

# Who and what, for search engines and AI assistants. Every page points at the same two @ids.
ORG = {'@type': 'Organization', '@id': SITE + '/#org', 'name': 'GN Apps Studio', 'url': SITE + '/', 'logo': SITE + '/assets/img/icon-256.png', 'email': EMAIL,
       'founder': {'@type': 'Person', 'name': 'George Nady'}, 'sameAs': [FACEBOOK]}
APP_ID = {'@id': SITE + '/#app'}


def pick(words, lang):
    return esc(words[LANGS.index(lang)])


def t(key, lang):
    return pick(S[key], lang)


def icon(name, cls=''):
    svg = (SRC / 'icons' / f'{name}.svg').read_text('utf-8')
    body = re.search(r'<svg.*?>(.*)</svg>', svg, re.S)[1]
    body = re.sub(r'\s+', ' ', body).strip()
    return (f'<svg class="i {cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')


def ahead(lang):
    return icon('chevron-left' if lang == 'ar' else 'chevron-right')


def store(lang, place):
    return esc(f'{STORE}&hl={lang}&referrer=' + quote(f'utm_source=pijom.github.io&utm_medium=website&utm_campaign={place}_{lang}', safe=''))


def get(lang, place, cls=''):
    return f'<a class="btn {cls}" href="{store(lang, place)}">{t("get", lang)}</a>'


def picture(name, w, h, alt='', lazy=True, cls=''):
    return (f'<img src="/assets/img/{name}" width="{w}" height="{h}" alt="{alt}"' + (f' class="{cls}"' if cls else '')
            + (' loading="lazy" decoding="async"' if lazy else '') + '>')


def art(key, w, h, lang=None, lazy=True, cls=''):
    """A picture from images.json. Without lang it is decoration, or its link already says it, so alt stays empty."""
    return picture(IMAGES[key]['file'] + '.webp', w, h, pick(IMAGES[key]['alt'], lang) if lang else '', lazy, cls)


def phone(shot, lang, alt, lazy=True):
    return f'<div class="phone">{picture(f"pijom-app-{shot}-{lang}.webp", 600, 1300, alt, lazy)}</div>'


# ---------------------------------------------------------------- articles
def inline(text):
    text = re.sub(r'\[([^\]]+)\]\((/[^)\s]*)\)', r'<a href="\2">\1</a>', esc(text))
    return text.replace('ⲡⲓϫⲱⲙ', '<span class="cop" lang="cop">ⲡⲓϫⲱⲙ</span>')


def plain(text):
    """The same words without the [link](/address/) marks."""
    return re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)


def clock(hour, lang):
    hour %= 24
    if lang == 'fr':
        return f'{hour} h'
    half = hour % 12 or 12
    if lang == 'en':
        return f'{half} {"AM" if hour < 12 else "PM"}'
    return f'{half} {"صباحًا" if hour < 12 else "مساءً"}'


def hours_list(lang):
    rows = ''
    for h in HOURS:
        a, b = clock(h['start'], lang), clock(h['end'], lang)
        time = {'ar': f'من {a} إلى {b}', 'en': f'{a} to {b}', 'fr': f'de {a} à {b}'}[lang]
        rows += f'<li><strong>{esc(h["name"][lang])}</strong><span>{time}</span><p>{esc(h["recalls"][lang])}</p></li>'
    return f'<ul class="times">{rows}</ul>'


def prose(text, lang):
    """The small part of Markdown that the articles use: ## headings, - lists, paragraphs, [links](/address/)."""
    out = []
    for block in re.split(r'\n\s*\n', text.strip()):
        lines = block.strip().split('\n')
        while lines and lines[0].startswith('## '):
            out.append(f'<h2>{inline(lines.pop(0)[3:])}</h2>')
        if not lines:
            continue
        if lines[0] == '{{hours}}':
            out.append(hours_list(lang))
        elif all(x.startswith('- ') for x in lines):
            out.append('<ul>' + ''.join(f'<li>{inline(x[2:])}</li>' for x in lines) + '</ul>')
        else:
            out.append(f'<p>{inline(" ".join(lines))}</p>')
    return '\n'.join(out)


def load_articles():
    found = []
    for folder in (SRC / 'news').iterdir():
        if not folder.is_dir():
            continue
        art = {'slug': folder.name}
        for lang in LANGS:
            top, body = (folder / f'{lang}.md').read_text('utf-8').split('\n\n', 1)
            meta = dict(line.split(': ', 1) for line in top.strip().split('\n'))
            art[lang] = {**meta, 'body': prose(body, lang)}
        art.update(date=art['ar']['date'], updated=art['ar'].get('updated', art['ar']['date']), order=int(art['ar']['order']), image=art['ar']['image'])
        found.append(art)
    # Newest first; articles of the same day follow their "order" line.
    return sorted(sorted(found, key=lambda a: a['order']), key=lambda a: a['date'], reverse=True)


ARTICLES = load_articles()


def date(art, lang):
    y, m, d = art['date'].split('-')
    return f'<time datetime="{art["date"]}">{int(d)} {MONTHS[lang][int(m) - 1]} {y}</time>'


def card(story, lang, lead=False, tag='h3'):
    a = story[lang]
    return (f'<a class="card{" lead" if lead else ""}" href="{BASE[lang]}news/{story["slug"]}/">'
            f'{art(story["image"], 1344, 756)}<div>{date(story, lang)}<{tag}>{esc(a["title"])}</{tag}><p>{esc(a["summary"])}</p></div></a>')


# ---------------------------------------------------------------- shared parts
def lang_links(lang, path):
    return ''.join(f'<a href="{path(x)}" hreflang="{x}" lang="{x}"{" aria-current=true" if x == lang else ""}>{NAMES[x]}</a>' for x in LANGS)


TABS = ('features', 'news', 'about', 'contact')


def header(lang, path, tab=''):
    base = BASE[lang]
    tabs = ''.join(f'<a href="{base}{x}/"{" aria-current=page" if x == tab else ""}>{t("nav_" + x, lang)}</a>' for x in TABS)
    brand = f'<a class="brand" href="{base}" aria-label="Pijom, {t("home", lang)}">{picture("logo.png", 96, 96, lazy=False)}<span class="cop" lang="cop">ⲡⲓϫⲱⲙ</span></a>'
    theme = f'<button class="round theme" type="button" aria-label="{t("theme", lang)}">{icon("moon")}{icon("sun")}</button>'
    return f'''<a class="skip" href="#main-{lang}">{t("skip", lang)}</a>
<header class="bar">
{brand}
<nav class="tabs" aria-label="{t("menu", lang)}">{tabs}</nav>
<details class="lang"><summary aria-label="{t("langs", lang)}: {NAMES[lang]}">{icon("globe")}<span>{NAMES[lang]}</span>{icon("chevron-down")}</summary><div>{lang_links(lang, path)}</div></details>
{theme}
<a class="btn small" href="{store(lang, "header")}">{t("get_short", lang)}</a>
<button class="round open-menu" type="button" aria-label="{t("menu", lang)}">{icon("menu")}</button>
</header>
<dialog class="menu" aria-label="{t("menu", lang)}">
<div class="menu-top">{brand}<button class="round close-menu" type="button" aria-label="{t("close", lang)}">{icon("x")}</button></div>
<nav>{"".join(f'<a href="{base}{x}/"{" aria-current=page" if x == tab else ""}>{t("nav_" + x, lang)}{ahead(lang)}</a>' for x in TABS)}<a href="/privacy.html#{lang}">{t("privacy", lang)}{ahead(lang)}</a></nav>
<div class="menu-tools"><div class="menu-langs">{lang_links(lang, path)}</div>{theme}</div>
{get(lang, "menu")}
</dialog>
'''


def footer(lang):
    base = BASE[lang]
    links = ''.join(f'<a href="{base}{x}/">{t("nav_" + x, lang)}</a>' for x in TABS)
    return f'''<footer class="foot">
<nav>{links}<a href="/privacy.html#{lang}">{t("privacy", lang)}</a><a href="{base}faq/">{t("nav_faq", lang)}</a><a href="{FACEBOOK}">Facebook</a></nav>
<div><span>{t("foot_line", lang)}</span><span>{t("copyright", lang)}</span></div>
</footer>'''


def end(lang, place):
    # When the app is out for iPhone or Linux, add its button (and a QR code) here.
    return f'''<section class="end">
{art("hour-none", 1344, 756, lang)}
<div><h2>{t("end_h", lang)}</h2>{get(lang, place)}<p>{t("end_p", lang)}</p></div>
</section>'''


def top(title, line, extra=''):
    return f'<section class="top"><h1>{title}</h1><p>{line}</p>{extra}</section>'


def head(lang, title, desc, url, alternates, image, data, preload=''):
    alt = ''.join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{u}">\n' for x, u in alternates.items())
    if alternates:
        alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}{alternates["en"]}">\n'
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>\n' for d in data)
    w, h = (1024, 500) if image.startswith('share-ar') or image.startswith('share-en') or image.startswith('share-fr') else (1200, 675)
    return f'''<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{SITE}{url}">
{alt}<meta property="og:type" content="{'article' if '/news/' in url and not url.endswith('/news/') else 'website'}">
<meta property="og:site_name" content="Pijom">
<meta property="og:locale" content="{dict(ar='ar_AR', en='en_US', fr='fr_FR')[lang]}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}/assets/img/{image}">
<meta property="og:image:width" content="{w}">
<meta property="og:image:height" content="{h}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3a0a10">
<link rel="icon" type="image/png" href="/assets/img/logo.png">
<link rel="apple-touch-icon" href="/assets/img/icon-256.png">
<link rel="preload" href="/assets/fonts/ElMessiri-Medium.woff2" as="font" type="font/woff2" crossorigin>
{preload}<script>(d=>{{let m;try{{m=localStorage.theme}}catch{{}}d.dataset.theme=m||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');d.classList.add('js')}})(document.documentElement)</script>
<link rel="stylesheet" href="/assets/site.css?{VERSION}">
<script src="/assets/site.js?{VERSION}" defer></script>
{ld}'''


def write(url, text):
    out = ROOT / url.lstrip('/')
    if url.endswith('/'):
        out = out / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, 'utf-8')


PICTURES = {}  # page address: its described pictures, for the sitemap


def crumbs(address, lang, title):
    """Home > section > article, as structured data."""
    steps = [('', t('home', lang))]
    if address.startswith('news/') and address != 'news/':
        steps.append(('news/', t('nav_news', lang)))
    steps.append((address, title.split(' | ')[0]))
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': n, 'name': html.unescape(name), 'item': SITE + BASE[lang] + a} for n, (a, name) in enumerate(steps, 1)]}


def page(address, lang, title, desc, main, tab='', image=None, data=(), preload='', cls=''):
    """Writes one page. address is '' for home, 'news/' and so on; each language has its own."""
    path = lambda x: BASE[x] + address
    PICTURES[path(lang)] = dict.fromkeys(re.findall(r'<img src="([^"]+)"[^>]* alt="[^"]', main) + re.findall(r'<img class="light on" src="([^"]+)"', main))
    if address:
        data = (*data, crumbs(address, lang, title))
    write(path(lang), f'''<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}">
<head>
{head(lang, title, desc, path(lang), {x: path(x) for x in LANGS}, image or f"share-{lang}.jpg", data, preload)}</head>
<body class="{cls}">
{header(lang, path, tab)}<main id="main-{lang}">
{main}
</main>
{footer(lang)}
</body>
</html>
''')


# ---------------------------------------------------------------- pages
def home(lang):
    base = BASE[lang]
    feat = lambda k, ic: f'<li>{icon(ic)}<h3>{t(k + "_h", lang)}</h3><p>{t(k + "_p", lang)}</p></li>'
    fact = lambda k, ic: f'<li>{icon(ic)}<h3>{t(k + "_h", lang)}</h3><p>{t(k + "_p", lang)}</p></li>'
    book = lambda k, name, inside, tag='': (
        f'<li><div class="vol"><div>{art(inside, 1344, 756)}</div>{art(f"book-{name}", 640, 960, lang)}</div>'
        f'<div><h3><a href="{base}features/#{name}">{t(k, lang)}</a></h3><p>{t(k + "_p", lang)}</p>{tag}</div></li>')
    lights = ''.join(f'<img class="light" data-src="/assets/img/{IMAGES["light-" + x]["file"]}.webp" width="1600" height="900" alt="">' for x in ('sunset', 'night', 'dawn'))
    faqs = ''.join(f'<details{" open" if n == 1 else ""}><summary>{t(f"q{n}", lang)}</summary><p>{t(f"a{n}", lang)}</p></details>' for n in range(1, 6))
    main = f'''<section class="hero">
<div class="lights"><img class="light on" src="/assets/img/{IMAGES["light-day"]["file"]}.webp" width="1600" height="900" alt="{pick(IMAGES["light-day"]["alt"], lang)}" fetchpriority="high">{lights}</div>
<canvas data-dust="70" aria-hidden="true"></canvas>
<div class="words"><h1>{t("hero_h", lang)}</h1><p>{t("hero_p", lang)}</p>
<div class="acts">{get(lang, "hero")}<a class="btn ghost" href="#video">{icon("play")}{t("hero_more", lang)}</a></div>
<small>{t("on_play", lang)}</small></div>
{phone("home", lang, t("alt_home", lang), lazy=False)}
<button class="round pause" type="button" aria-label="{t("pause", lang)}" data-play="{t("play", lang)}" data-pause="{t("pause", lang)}">{icon("pause")}{icon("play")}</button>
</section>

<section class="band mid" id="video">
<h2>{t("video_h", lang)}</h2><p class="lead">{t("video_p", lang)}</p>
<div class="video"><video controls controlslist="nodownload" disablepictureinpicture playsinline preload="none" poster="/assets/img/video-{lang}.webp" width="1280" height="720" src="/assets/video/pijom-{lang}.mp4"></video>
<button class="play" type="button" aria-label="{t("video_play", lang)}">{icon("play")}</button></div>
</section>

<section class="opening"><div class="pin">
<div class="words"><h2>{t("book_h", lang)}</h2><p class="lead">{t("book_p", lang)}</p><a class="btn ghost" href="{base}about/">{t("book_link", lang)}</a></div>
<div class="stage" aria-hidden="true"><canvas data-dust="0"></canvas><div class="book">
<div class="back"></div><div class="pages"></div>
<div class="leaf l3"><div></div><div><span class="cop">ⲡⲓϫⲱⲙ</span></div></div><div class="leaf l2"><div></div><div></div></div>
<div class="leaf l1"><div></div><div></div></div>
<div class="cover">{art("book-agpeya", 640, 960)}<div></div></div>
<div class="glow"></div></div>
<div class="rise">{phone("home", lang, "")}</div></div>
</div></section>

<section class="band mid paper">
<h2>{t("three_h", lang)}</h2>
<ul class="books">{book("ag", "agpeya", "hour-prime")}{book("bi", "bible", "lectern")}{book("eu", "euchologion", "altar", f'<span class="beta">{t("beta", lang)}</span>')}{book("ps", "psalmody", "virgins", f'<span class="beta">{t("beta", lang)}</span>')}{book("ka", "katameros", "katameros", f'<span class="beta">{t("beta", lang)}</span>')}</ul>
</section>

<section class="band mid show">
<h2>{t("show_h", lang)}</h2>
<div class="daily"><ul>{feat("s1", "headphones")}{feat("s2", "highlighter")}</ul>
<div class="phones">{phone("audio", lang, t("alt_audio", lang))}{phone("study", lang, t("alt_study", lang))}</div>
<ul>{feat("s3", "calendar-days")}{feat("s4", "bell")}</ul></div>
<a class="more" href="{base}features/">{t("all_features", lang)}{ahead(lang)}</a>
</section>

<section class="band leather">
<h2>{t("more_h", lang)}</h2>
<ul class="facts">{fact("p1", "ban")}{fact("p2", "user-x")}{fact("p3", "wifi-off")}</ul>
</section>

<section class="band">
<div class="row"><h2>{t("news_h", lang)}</h2><a class="more" href="{base}news/">{t("news_all", lang)}{ahead(lang)}</a></div>
<div class="cards">{"".join(card(a, lang, lead=i == 0) for i, a in enumerate(ARTICLES[:3]))}</div>
</section>

<section class="band paper"><div class="faq"><h2>{t("faq_h", lang)}</h2><div>{faqs}<a class="more" href="{base}faq/">{t("faq_all", lang)}{ahead(lang)}</a></div></div></section>

{end(lang, "home")}'''
    site = {'@context': 'https://schema.org', '@type': 'WebSite', '@id': SITE + '/#site', 'name': 'Pijom', 'alternateName': ['بيجوم', 'ⲡⲓϫⲱⲙ'], 'url': SITE + '/', 'inLanguage': list(LANGS), 'publisher': {'@id': ORG['@id']}}
    app = {'@context': 'https://schema.org', '@type': 'MobileApplication', **APP_ID, 'name': 'Pijom', 'alternateName': ['بيجوم', 'ⲡⲓϫⲱⲙ', 'Pijom: Agpeya, Bible, Liturgy'],
           'description': html.unescape(t('desc', lang)), 'url': SITE + base, 'image': f'{SITE}/assets/img/share-{lang}.jpg', 'installUrl': STORE, 'sameAs': [STORE],
           'screenshot': [f'{SITE}/assets/img/pijom-app-{x}-{lang}.webp' for x in ('home', 'agpeya', 'katameros', 'search', 'audio', 'study')],
           'featureList': [html.unescape(f'{pick(x["h"], lang)}: {pick(x["p"], lang)}') for x in P['features']['blocks']],
           'operatingSystem': 'Android', 'applicationCategory': 'LifestyleApplication', 'inLanguage': list(LANGS), 'isAccessibleForFree': True,
           'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'USD'}, 'author': ORG}
    film = {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': html.unescape(t('video_h', lang)), 'description': html.unescape(t('video_p', lang)),
            'thumbnailUrl': f'{SITE}/assets/img/video-{lang}.webp', 'contentUrl': f'{SITE}/assets/video/pijom-{lang}.mp4', 'uploadDate': '2026-12-23T00:00:00Z', 'duration': 'PT33S', 'inLanguage': lang}
    page('', lang, t('title', lang), t('desc', lang), main, data=(site, app, film), cls='home',
         preload=f'<link rel="preload" href="/assets/img/{IMAGES["light-day"]["file"]}.webp" as="image">\n')


def features(lang):
    f, out = P['features'], ''
    for n, b in enumerate(f['blocks']):
        shot = phone(b['shot'], lang, pick(b['alt'], lang)) if 'shot' in b else art(b['cover'], 640, 960, lang, cls='cover-art')
        points = ''.join(f'<li>{icon("check")}<span>{pick(x, lang)}</span></li>' for x in b['points'])
        beta = f' <span class="beta">{t("beta", lang)}</span>' if b.get('beta') else ''
        out += f'''<section class="block{' paper' if n % 2 else ''}" id="{b['id']}"><div><h2>{pick(b['h'], lang)}{beta}</h2><p class="lead">{pick(b['p'], lang)}</p><ul>{points}</ul></div>{shot}</section>\n'''
    page('features/', lang, pick(f['title'], lang), pick(f['desc'], lang), top(pick(f['h'], lang), pick(f['p'], lang)) + out + end(lang, 'features'), 'features')


def news(lang):
    n = P['news']
    cards = ''.join(card(a, lang, lead=i == 0, tag='h2') for i, a in enumerate(ARTICLES))
    page('news/', lang, pick(n['title'], lang), pick(n['desc'], lang),
         top(pick(n['h'], lang), pick(n['p'], lang)) + f'<section class="band"><div class="cards list">{cards}</div></section>' + end(lang, 'news'), 'news')
    for story in ARTICLES:
        a, others = story[lang], [x for x in ARTICLES if x is not story][:3]
        photo = IMAGES[story['image']]
        url = f'{BASE[lang]}news/{story["slug"]}/'
        data = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': a['title'], 'description': a['summary'], 'datePublished': story['date'], 'dateModified': story['updated'], 'about': APP_ID,
                'image': {'@type': 'ImageObject', 'url': f'{SITE}/assets/img/{photo["file"]}.jpg', 'caption': photo['alt'][LANGS.index(lang)], 'width': 1200, 'height': 675}, 'inLanguage': lang, 'mainEntityOfPage': SITE + url,
                'author': ORG, 'publisher': {'@id': ORG['@id']}}
        main = (top(esc(a['title']), date(story, lang)) + f'<article class="band"><div class="read">{art(story["image"], 1344, 756, lang, lazy=False)}{a["body"]}{get(lang, "article")}</div></article>'
                + f'<section class="band paper"><div class="row"><h2>{t("more_news", lang)}</h2><a class="more" href="{BASE[lang]}news/">{t("news_all", lang)}{ahead(lang)}</a></div><div class="cards pair">{"".join(card(x, lang) for x in others)}</div></section>')
        page(f'news/{story["slug"]}/', lang, esc(a['title']) + ' | ' + ('بيجوم' if lang == 'ar' else 'Pijom'), esc(a['summary']), main, 'news', image=photo['file'] + '.jpg', data=(data,))


def about(lang):
    a = P['about']
    glance = ''.join(f'<div><dt>{pick(k, lang)}</dt><dd>{inline(v[LANGS.index(lang)])}</dd></div>' for k, v in P['facts'])
    data = {'@context': 'https://schema.org', '@type': 'AboutPage', 'name': html.unescape(pick(a['title'], lang)), 'url': f'{SITE}{BASE[lang]}about/', 'inLanguage': lang, 'mainEntity': APP_ID, 'publisher': ORG}
    facts = ''.join(f'<li>{icon(i)}<h3>{t(k + "_h", lang)}</h3><p>{t(k + "_p", lang)}</p></li>' for k, i in (('p1', 'ban'), ('p2', 'user-x'), ('p3', 'wifi-off')))
    page('about/', lang, pick(a['title'], lang), pick(a['desc'], lang),
         top(pick(a['h'], lang), pick(a['p'], lang)) + f'<section class="band"><div class="read">{prose((SRC / f"about.{lang}.md").read_text("utf-8"), lang)}<h2>{t("facts_h", lang)}</h2><dl class="glance">{glance}</dl></div></section>'
         f'<section class="band leather"><h2>{t("more_h", lang)}</h2><ul class="facts">{facts}</ul></section>' + end(lang, 'about'), 'about', data=(data,))


def faq(lang):
    f, i = P['faq'], LANGS.index(lang)
    asked = [(x['q'][i], x['a'][i]) for x in FAQ]
    # Google stopped showing FAQ results in May 2026; the block stays because other engines may still read it.
    data = {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': lang, 'about': APP_ID, 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in asked]}
    body = ''.join(f'<h2>{esc(q)}</h2><p>{inline(a)}</p>' for q, a in asked)
    page('faq/', lang, pick(f['title'], lang), pick(f['desc'], lang), top(pick(f['h'], lang), pick(f['p'], lang))
         + f'<section class="band"><div class="read">{body}</div></section>' + end(lang, 'faq'), data=(data,))


# The contact form is switched off (George, 2026-12-23): the page shows an email link only.
# GitHub Pages cannot receive messages, so to switch it on: pick a form service, put its address in
# action="", take the <!-- --> off, and take the comment off ".form" in site.css.
FORM = '''<!-- Contact form, switched off
<form class="form" action="" method="post">
<label>{name}<input name="name" autocomplete="name" required></label>
<label>{mail}<input name="email" type="email" autocomplete="email" required></label>
<label>{text}<textarea name="message" rows="6" required></textarea></label>
<button class="btn">{send}</button>
</form>
-->'''
FORM_WORDS = {'ar': dict(name='الاسم', mail='الإيميل', text='الرسالة', send='أرسل الرسالة'),
              'en': dict(name='Name', mail='Email', text='Message', send='Send the message'),
              'fr': dict(name='Nom', mail='E-mail', text='Message', send='Envoyer le message')}


def contact(lang):
    c = P['contact']
    w = lambda k: pick(c[k], lang)
    link = f'mailto:{EMAIL}?subject=' + quote(html.unescape(w('mail_subject')))
    tips = ''.join(f'<li>{pick(x, lang)}</li>' for x in c['tips'])
    page('contact/', lang, w('title'), w('desc'), top(w('h'), w('p')) + f'''<section class="band"><div class="two">
<div class="read"><h2>{w('mail_h')}</h2><p>{w('mail_p')}</p><a class="btn" href="{link}">{icon("mail")}{w('mail_btn')}</a>
<dl><div><dt>{w('mail')}</dt><dd><a href="{link}">{EMAIL}</a></dd></div><div><dt>Facebook</dt><dd><a href="{FACEBOOK}">facebook.com/pijomapp</a></dd></div></dl>
{FORM.format(**FORM_WORDS[lang])}</div>
<div class="read"><h2>{w('tips_h')}</h2><ul>{tips}</ul></div>
</div></section>''', 'contact')


def privacy():
    """One page, three languages. #ar and #fr choose the language with CSS alone; English shows first, as before."""
    body = (SRC / 'privacy_body.html').read_text('utf-8')
    path = lambda x: f'#{x}'
    parts = ''
    for lang in ('en', 'ar', 'fr'):
        policy = re.search(rf'<!-- {lang} -->\n(.*?)\n<!-- /{lang} -->', body, re.S)[1]
        parts += f'''<div class="policy" id="{lang}" lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}" data-title="{t('privacy', lang)} | Pijom">
{header(lang, path)}<main id="main-{lang}">
{top(t("privacy", lang), '<bdi>Pijom: Agpeya, Bible, Liturgy</bdi><br><code>com.george.newagbia2020</code>')}
<section class="band"><div class="read">
{policy}
</div></section>
</main>
{footer(lang)}
</div>
'''
    write('/privacy.html', f'''<!DOCTYPE html>
<html lang="en">
<head>
{head('en', 'Privacy Policy — Pijom: Agpeya, Bible, Liturgy', 'Privacy Policy for Pijom: Agpeya, Bible, Liturgy (com.george.newagbia2020) by GN Apps Studio.', '/privacy.html', {}, 'share-en.jpg', ())}</head>
<body class="policies">
{parts}</body>
</html>
''')


def not_found():
    write('/404.html', f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
{head('ar', t('nf_h', 'ar') + ' | Pijom', t('nf_p', 'ar'), '/404.html', {}, 'share-ar.jpg', ()).replace('max-image-preview:large', 'noindex')}</head>
<body>
{header('ar', lambda x: BASE[x])}<main id="main-ar">
{top(t('nf_h', 'ar'), t('nf_p', 'ar'))}
<section class="band mid">{''.join(f'<p lang="{x}" dir="{"rtl" if x == "ar" else "ltr"}">{"" if x == "ar" else t("nf_h", x) + ". "}<a class="more" href="{BASE[x]}">{t("home", x)} ({NAMES[x]})</a></p>' for x in LANGS)}</section>
</main>
{footer('ar')}
</body>
</html>
''')


def sitemap():
    addresses = ['', 'features/', 'news/', 'faq/', 'about/', 'contact/'] + [f'news/{a["slug"]}/' for a in ARTICLES]
    changed = {f'news/{a["slug"]}/': f'<lastmod>{a["updated"]}</lastmod>' for a in ARTICLES}
    photos = lambda url: ''.join(f'<image:image><image:loc>{SITE}{x}</image:loc></image:image>' for x in PICTURES[url])
    urls = ''
    for a in addresses:
        links = ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{SITE}{BASE[x]}{a}"/>' for x in LANGS)
        urls += ''.join(f'<url><loc>{SITE}{BASE[x]}{a}</loc>{changed.get(a, "")}{links}{photos(BASE[x] + a)}</url>\n' for x in LANGS)
    write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          f'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n{urls}<url><loc>{SITE}/privacy.html</loc></url>\n</urlset>\n')


# "*" already lets everyone in. The names say it out loud, and are the place to close one door later.
SEARCH_BOTS = 'OAI-SearchBot ChatGPT-User Claude-SearchBot Claude-User PerplexityBot Perplexity-User Googlebot Bingbot Applebot DuckAssistBot MistralAI-User'.split()
TRAINING_BOTS = 'GPTBot ClaudeBot Google-Extended Applebot-Extended CCBot Meta-ExternalAgent Amazonbot'.split()


def robots():
    group = lambda note, bots: f'# {note}\n' + ''.join(f'User-agent: {b}\n' for b in bots) + 'Allow: /\n\n'
    write('/robots.txt', group('Everyone is welcome.', ['*'])
          + group('Search engines and assistants that answer with a link to the page.', SEARCH_BOTS)
          + group('AI companies that learn from public pages. To refuse one, move its line to a group of its own with "Disallow: /".', TRAINING_BOTS)
          + f'Sitemap: {SITE}/sitemap.xml\n')


def llms():
    """llms.txt: the site in one plain page (llmstxt.org). Google ignores it and few bots read it; it costs nothing."""
    en = LANGS.index('en')
    link = lambda lang, a, name, note: f'- [{html.unescape(name)}]({SITE}{BASE[lang]}{a}): {html.unescape(note)}\n'
    pages = lambda lang: link(lang, '', t('title', lang), t('desc', lang)) + ''.join(
        link(lang, x + '/', pick(P[x]['title'], lang), pick(P[x]['desc'], lang)) for x in ('features', 'faq', 'about', 'news', 'contact')) + ''.join(
        link(lang, f'news/{a["slug"]}/', esc(a[lang]['title']), esc(a[lang]['summary'])) for a in ARTICLES)
    write('/llms.txt', f'''# Pijom

> {S['desc'][en]}

{''.join(f"- {k[en]}: {v[en]}" + chr(10) for k, v in P['facts'])}- Google Play: {STORE}
- Contact: {EMAIL}

## Features

{''.join(f"### {b['h'][en]}" + chr(10) + chr(10) + ''.join(f"- {x[en]}" + chr(10) for x in b['points']) + chr(10) for b in P['features']['blocks'])}## Questions

{''.join(f"### {x['q'][en]}" + chr(10) + chr(10) + plain(x['a'][en]) + chr(10) + chr(10) for x in FAQ)}## Pages in English

{pages('en')}- [Privacy policy]({SITE}/privacy.html): What the app keeps on the device, in English, Arabic and French.

## الصفحات بالعربية

{pages('ar')}
## Pages en français

{pages('fr')}''')


if __name__ == '__main__':
    for language in LANGS:
        home(language), features(language), news(language), faq(language), about(language), contact(language)
    privacy()
    not_found()
    sitemap()
    robots()
    llms()
