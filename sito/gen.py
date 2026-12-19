"""Costruisce il sito pubblico di Not Yet nella cartella docs/ (servita da GitHub Pages).

Uso, dalla radice del repository:
  python3 sito/gen.py                      ricostruisce docs/ dai file attuali
  python3 sito/gen.py --edizione AAAA-MM-GG  registra prima la rilevazione della settimana
                                           nell'archivio (sito/archivio.json), poi ricostruisce

Sorgenti: sito/index.html (pagina unica del sito), sito/assets/ (icone, immagini, robots.txt),
file JSON nella radice (dati), sito/archivio.json (rilevazioni archiviate).
Non modificare a mano i file in docs/: vengono rigenerati.
"""
import datetime, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITO = os.path.join(ROOT, 'sito')
OUT = os.path.join(ROOT, 'docs')
SITE = 'https://www.notyetquantum.eu'
DATA_FILES = ['data.json', 'policy.json', 'news.json', 'indicators.json', 'about.json']
PAGES = ['home', 'policy', 'data', 'news', 'briefing', 'toolkit', 'approach', 'about', 'method']
RT = {
    'en': {'home': '/', 'policy': '/policy/', 'data': '/data/', 'news': '/news/', 'briefing': '/briefing/',
           'toolkit': '/toolkit/', 'approach': '/why-sociology/', 'about': '/initiative/', 'method': '/method/', 'archive': '/archive/'},
    'it': {'home': '/it/', 'policy': '/it/politiche/', 'data': '/it/dati/', 'news': '/it/notizie/',
           'briefing': '/it/briefing/', 'toolkit': '/it/toolkit/', 'approach': '/it/perche-la-sociologia/',
           'about': '/it/iniziativa/', 'method': '/it/metodo/', 'archive': '/it/archivio/'},
}
SITENAME = {'en': 'Not Yet · Sociotechnical Observatory on Quantum Futures',
            'it': 'Not Yet · Osservatorio sociotecnico sui futuri quantistici'}
TITLE = {
    'en': {'home': '', 'policy': 'Quantum policy', 'data': 'Data', 'news': 'News', 'briefing': 'Science briefing',
           'toolkit': 'Toolkit', 'approach': 'Why sociology', 'about': 'The initiative', 'method': 'Method and data collection', 'archive': 'Archive'},
    'it': {'home': '', 'policy': 'Politiche quantistiche', 'data': 'Dati', 'news': 'Notizie',
           'briefing': 'Briefing scientifico', 'toolkit': 'Toolkit', 'approach': 'Perché la sociologia',
           'about': "L'iniziativa", 'method': 'Metodo e raccolta dei dati', 'archive': 'Archivio'},
}
DESC = {
    'en': {
        'home': 'Not Yet is a sociotechnical observatory on quantum futures. Every week it follows quantum technology policy, news, research and dated promises through the Science and Technology Studies lens. Conceived and led by Suania Acampa.',
        'policy': 'European, national and international quantum technology strategies, laws and statements, on a map and a timeline, read through the frames they use to describe the quantum future.',
        'data': 'Public investment, European public funds, patents and public opinion on quantum technologies, with the distance between observed figures and projections.',
        'method': 'How the Not Yet observatory collects and codes its data: sources, weekly collection, theory-driven codebook, supervised automatic coding, limits, open data on Zenodo and how to cite them.',
        'news': 'Weekly quantum technology news from Europe, Italy and the world, organised by priority issues and coded by narrative register, stabilisation and type of evidence.',
        'briefing': 'A weekly briefing on new social science research on quantum and emerging technologies, followed by key results in quantum key distribution, fault tolerant computing and sensing.',
        'toolkit': 'Interactive tools for a sociological reading of quantum technologies: the expectations barometer, the promise ledger, the actor network, the historical trend and a critical reader for any news item.',
        'approach': 'Why sociology should study quantum technologies now, while choices about who will control them and whom they will serve are still open. A plain language introduction.',
        'about': 'Not Yet is an independent research initiative conceived and led by sociologist Suania Acampa, born from the post-doc project Tales of the Future at the University of Naples Federico II.',
        'archive': 'Every weekly update of the Not Yet observatory, kept as a fixed page: social science research, physics results, institutional documents and news on quantum technologies.',
    },
    'it': {
        'home': "Not Yet è un osservatorio sociotecnico sui futuri quantistici. Ogni settimana segue politiche, notizie, ricerca e promesse datate sulle tecnologie quantistiche con lo sguardo degli Science and Technology Studies. Ideato e diretto da Suania Acampa.",
        'policy': "Strategie, leggi e dichiarazioni europee, nazionali e internazionali sulle tecnologie quantistiche, su mappa e linea del tempo, lette attraverso i frame con cui raccontano il futuro quantistico.",
        'data': "Investimenti, fondi pubblici europei, brevetti e opinione pubblica sulle tecnologie quantistiche, con la distanza fra cifre osservate e proiezioni.",
        'method': "Come l'osservatorio Not Yet raccoglie e codifica i dati: fonti, rilevazione settimanale, codebook theory driven, codifica automatica supervisionata, limiti, dati aperti su Zenodo e come citarli.",
        'news': "Le notizie della settimana sulle tecnologie quantistiche dall'Europa, dall'Italia e dal mondo, ordinate per temi prioritari e codificate per registro narrativo, stabilizzazione e tipo di fonte.",
        'briefing': "Il briefing settimanale sulle nuove ricerche di scienze sociali sulle tecnologie quantistiche ed emergenti, seguito dai principali risultati su distribuzione quantistica delle chiavi, calcolo fault tolerant e sensing.",
        'toolkit': "Strumenti interattivi per una lettura sociologica delle tecnologie quantistiche: il barometro delle aspettative, il registro delle promesse, la rete degli attori, l'andamento storico e un lettore critico per ogni notizia.",
        'approach': "Perché la sociologia deve occuparsi adesso delle tecnologie quantistiche, mentre le scelte su chi le controllerà e a chi serviranno sono ancora aperte. Una spiegazione in parole semplici.",
        'about': "Not Yet è un'iniziativa di ricerca indipendente ideata e diretta dalla sociologa Suania Acampa, nata dal progetto post-doc Tales of the Future all'Università di Napoli Federico II.",
        'archive': "Tutte le rilevazioni settimanali dell'osservatorio Not Yet, conservate come pagine fisse: ricerca sociale, risultati di fisica, documenti istituzionali e notizie sulle tecnologie quantistiche.",
    },
}
OG_DESC_HOME_IT = "Il futuro quantistico è già qui. Le tecnologie quantistiche non ancora. Monitoraggio settimanale di politiche, notizie e ricerca sul quantum con lo sguardo degli Science and Technology Studies."
OG_LOCALE = {'en': ('en_GB', 'it_IT'), 'it': ('it_IT', 'en_GB')}
MESI = {'it': ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'],
        'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']}

E = html.escape


def A(v):
    return html.escape(str(v), quote=True)


def F(o, k, lang):
    return o.get(k + '_en') if lang == 'en' and o.get(k + '_en') else o.get(k, '')


def fdate(d, lang):
    p = str(d).split('-')
    y = p[0]
    if len(p) == 1:
        return y
    m = MESI[lang][int(p[1]) - 1]
    if len(p) == 2:
        return '%s %s' % (m, y)
    return '%d %s %s' % (int(p[2]), m, y)


def load(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return json.load(f)


SRC = open(os.path.join(SITO, 'index.html'), encoding='utf-8').read()


# ---------------------------------------------------------------- pagine del sito

def head(s, lang, key, title, desc, urls):
    """urls: {'en': path, 'it': path} della pagina corrente."""
    url = SITE + urls[lang]
    s = s.replace('<html lang="en" class="en">', '<html lang="en" class="en">' if lang == 'en' else '<html lang="it">', 1)
    s = re.sub(r'<title>.*?</title>', '<title>' + E(title) + '</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + A(desc) + '">', s, count=1)
    alt = ('<link rel="alternate" hreflang="en" href="%s">\n<link rel="alternate" hreflang="it" href="%s">\n'
           '<link rel="alternate" hreflang="x-default" href="%s">') % (SITE + urls['en'], SITE + urls['it'], SITE + urls['en'])
    s = s.replace('<link rel="canonical" href="https://www.notyetquantum.eu/">', '<link rel="canonical" href="' + url + '">\n' + alt, 1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + A(title) + '">', s, count=1)
    if key != 'home':
        s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + A(desc) + '">', s, count=1)
    elif lang == 'it':
        s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + A(OG_DESC_HOME_IT) + '">', s, count=1)
    s = s.replace('<meta property="og:url" content="https://www.notyetquantum.eu/">', '<meta property="og:url" content="' + url + '">', 1)
    s = s.replace('<meta property="og:locale" content="en_GB"><meta property="og:locale:alternate" content="it_IT">',
                  '<meta property="og:locale" content="%s"><meta property="og:locale:alternate" content="%s">' % OG_LOCALE[lang], 1)
    if lang == 'it':
        s = s.replace('<meta property="og:image:alt" content="Not Yet, Sociotechnical Observatory on Quantum Futures">',
                      '<meta property="og:image:alt" content="Not Yet, Osservatorio sociotecnico sui futuri quantistici">', 1)
    for f in ('favicon.svg', 'favicon-32.png', 'apple-touch-icon.png'):
        s = s.replace('href="%s"' % f, 'href="/%s"' % f, 1)
    return s


def body_links(body, lang):
    def lnk(m):
        k = m.group(1)
        return 'href="%s" data-k="%s"' % (RT[lang][k], k) if k in PAGES else m.group(0)
    body = re.sub(r'href="#([a-z]+)"', lnk, body)
    # link all'archivio nel piè di pagina
    arch = '<a href="%s">%s</a>' % (RT[lang]['archive'], 'Archivio' if lang == 'it' else 'Archive')
    body = re.sub(r'(<div class="fl">.*?)(\n</div>)', lambda m: m.group(1) + arch + m.group(2), body, count=1, flags=re.S)
    lic = ('Dati aperti con licenza <a href="https://creativecommons.org/licenses/by/4.0/deed.it" rel="license noopener" target="_blank" style="color:inherit">CC BY 4.0</a> · DOI <a href="https://doi.org/10.5281/zenodo.25385094" target="_blank" rel="noopener" style="color:inherit">10.5281/zenodo.25385094</a>'
           if lang == 'it' else 'Open data under a <a href="https://creativecommons.org/licenses/by/4.0/" rel="license noopener" target="_blank" style="color:inherit">CC BY 4.0</a> licence · DOI <a href="https://doi.org/10.5281/zenodo.25385094" target="_blank" rel="noopener" style="color:inherit">10.5281/zenodo.25385094</a>')
    body = body.replace('<p id="f-u">', '<p style="font-size:13px;color:var(--soft);margin:6px 0 0">%s</p><p id="f-u">' % lic, 1)
    if lang == 'it':
        body = body.replace('<button class="lang" id="lang" type="button" aria-label="Passa all\'italiano">IT</button>',
                            '<button class="lang" id="lang" type="button" aria-label="Switch to English">EN</button>', 1)
    return body


def split_script(s):
    i = s.index('<script>', s.index('</main>'))
    return s[:i], s[i:]


def prerender_lists(s, lang):
    """Inserisce nei contenitori delle sezioni una versione statica dei dati,
    leggibile dai motori di ricerca; lo script della pagina la sostituisce al caricamento."""
    d, p, n = load('data.json'), load('policy.json'), load('news.json')
    def ul(items):
        return '<ul class="arch-list">' + ''.join(items) + '</ul>'
    docs = sorted(p.get('documenti', []), key=lambda x: str(x.get('data', '')), reverse=True)
    blocks = {
        'docs': ul(li(F(x, 'titolo', lang), x.get('url'), [x.get('ente', ''), fdate(x['data'], lang) if x.get('data') else ''], F(x, 'sintesi', lang), '', lang) for x in docs),
        'nl': ul(li(F(x, 't', lang), x.get('url'), [x.get('fonte', ''), fdate(x['data'], lang) if x.get('data') else ''], '', '', lang)
                 for x in sorted(n.get('notizie', []), key=lambda x: str(x.get('data', '')), reverse=True)),
        'soc': ul(li(x.get('titolo', ''), x.get('url'), [x.get('autori', ''), F(x, 'sede', lang), fdate(x['data'], lang) if x.get('data') else ''], F(x, 'sintesi', lang), F(x, 'perche', lang), lang)
                  for x in sorted(d.get('sociali', []), key=lambda x: str(x.get('data', '')), reverse=True)),
        'cards': ul(li(F(x, 't', lang), x.get('url'), [x.get('cite', '')], F(x, 'res', lang), '', lang) for x in d.get('schede', [])),
    }
    for k, h in blocks.items():
        s = re.sub(r'(id="%s"[^>]*>)' % k, lambda m: m.group(1) + h, s, count=1)
    return s


def jsonld_page(lang, key, title, desc, urls, extra=None):
    url = SITE + urls[lang]
    g = [{"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc,
          "inLanguage": lang, "isPartOf": {"@id": SITE + "/#website"}, "publisher": {"@id": SITE + "/#org"}}]
    if key != 'home':
        crumbs = [{"@type": "ListItem", "position": 1, "name": "Not Yet", "item": SITE + RT[lang]['home']}]
        if extra and extra.get('crumb_archive'):
            crumbs.append({"@type": "ListItem", "position": 2, "name": TITLE[lang]['archive'], "item": SITE + RT[lang]['archive']})
        crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": title.split(' · ')[0], "item": url})
        g.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    if extra and extra.get('items'):
        g.append({"@type": "ItemList", "name": title.split(' · ')[0], "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": u, "name": nm} for i, (nm, u) in enumerate(extra['items'][:50]) if u]})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False) + '</script>\n'


def feed_links(lang):
    return ('<link rel="alternate" type="application/rss+xml" title="Not Yet (EN)" href="/archive/feed.xml">\n'
            '<link rel="alternate" type="application/rss+xml" title="Not Yet (IT)" href="/it/archivio/feed.xml">\n')


def section_page(lang, page):
    title = (TITLE[lang][page] + ' · ' if TITLE[lang][page] else '') + SITENAME[lang]
    s = head(SRC, lang, page, title, DESC[lang][page], {l: RT[l][page] for l in RT})
    s = s.replace("const loc=f=>fetch(f,", "const loc=f=>fetch('/'+f,", 1)

    def sec(m):
        p = m.group(2)
        return '<section class="page" id="p-%s" data-p="%s"%s>' % (p, p, '' if p == page else ' hidden')
    s = re.sub(r'<section class="page" id="p-([a-z]+)" data-p="([a-z]+)"( hidden)?>', sec, s)
    s = prerender_lists(s, lang)
    items = None
    if page == 'briefing':
        d = load('data.json')
        items = [(x.get('titolo', ''), x.get('url')) for x in d.get('sociali', [])]
    elif page == 'policy':
        items = [(F(x, 'titolo', lang), x.get('url')) for x in load('policy.json').get('documenti', [])]
    elif page == 'news':
        items = [(F(x, 't', lang), x.get('url')) for x in load('news.json').get('notizie', [])]
    s = s.replace('</head>', jsonld_page(lang, page, title, DESC[lang][page], {l: RT[l][page] for l in RT}, {'items': items} if items else None)
                  + feed_links(lang) + ARCH_CSS + '\n</head>', 1)
    body, tail = split_script(s)
    return body_links(body, lang) + tail


# ---------------------------------------------------------------- archivio

ARCH_CSS = """<style>
.arch-list{display:grid;gap:14px;margin:0;padding:0;list-style:none}
.arch-list li{padding:14px 0;border-top:1px solid var(--line)}
.arch-list li:first-child{border-top:0;padding-top:0}
.arch-list h4{font-size:19px;font-weight:500;line-height:1.3;margin:0 0 6px}
.arch-list h4 a{color:var(--ink);text-decoration:none}
.arch-list h4 a:hover{color:var(--sky)}
.arch-list .meta{font-size:14px;color:var(--soft);margin:0 0 8px}
.arch-list .why{font-size:15px;color:var(--soft);border-left:3px solid var(--pink);padding-left:12px}
.arch-sec{margin-bottom:20px}
.arch-sec h3{margin-bottom:16px}
.arch-nav{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.arch-nav a{text-decoration:none;display:inline-flex;align-items:center}
a.lang{display:inline-flex;align-items:center;justify-content:center;text-decoration:none}
</style>"""

L10N = {
    'it': {'kick': 'Archivio', 'ed': 'Rilevazione del %s', 'start': "Avvio dell'osservatorio, %s",
           'soc': 'Scienze sociali', 'fis': 'Fisica e matematica', 'pol': 'Documenti istituzionali', 'news': 'Notizie',
           'all': 'Tutte le rilevazioni', 'live': "Vai all'osservatorio aggiornato", 'items': 'voci',
           'checks': 'Che cosa è stato controllato', 'arch_h': 'Le rilevazioni settimanali',
           'arch_p': "Ogni venerdì l'osservatorio aggiorna politiche, notizie, dati e briefing scientifico. Qui ogni rilevazione resta consultabile così com'era, con le voci aggiunte in quella settimana.",
           'upd': 'Ultimo aggiornamento: ', 'read': 'Perché conta: '},
    'en': {'kick': 'Archive', 'ed': 'Update of %s', 'start': 'Observatory launch, %s',
           'soc': 'Social sciences', 'fis': 'Physics and mathematics', 'pol': 'Institutional documents', 'news': 'News',
           'all': 'All updates', 'live': 'Go to the current observatory', 'items': 'items',
           'checks': 'What was checked', 'arch_h': 'Weekly updates',
           'arch_p': 'Every Friday the observatory updates policies, news, data and the science briefing. Each update stays available here as it was, with the items added that week.',
           'upd': 'Last update: ', 'read': 'Why it matters: '},
}


def ed_title(ed, lang):
    t = L10N[lang]['start'] if ed.get('avvio') else L10N[lang]['ed']
    return t % fdate(ed['data'], lang)


def ed_path(ed, lang):
    return RT[lang]['archive'] + ed['data'] + '/'


def li(title, url, meta, text, why, lang):
    h = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (A(url), E(title)) if url else E(title)
    out = '<li><h4>%s</h4>' % h
    if meta:
        out += '<p class="meta">%s</p>' % E(' · '.join(m for m in meta if m))
    if text:
        out += '<p>%s</p>' % E(text)
    if why:
        out += '<p class="why">%s</p>' % E(why)
    return out + '</li>'


def ed_sections(ed, lang):
    T = L10N[lang]
    blocks = []
    soc = sorted(ed['voci'].get('sociali', []), key=lambda x: str(x.get('data', '')), reverse=True)
    if soc:
        items = [li(x.get('titolo', ''), x.get('url'), [x.get('autori', ''), F(x, 'sede', lang), F(x, 'tipo', lang), fdate(x['data'], lang) if x.get('data') else ''],
                    F(x, 'sintesi', lang), F(x, 'perche', lang), lang) for x in soc]
        blocks.append(('soc', items))
    fis = ed['voci'].get('schede', [])
    if fis:
        items = [li(F(x, 't', lang), x.get('url'), [x.get('cite', '')], F(x, 'res', lang), F(x, 'lettura', lang), lang) for x in fis]
        blocks.append(('fis', items))
    pol = sorted(ed['voci'].get('documenti', []), key=lambda x: str(x.get('data', '')), reverse=True)
    if pol:
        items = [li(F(x, 'titolo', lang), x.get('url'), [x.get('ente', ''), fdate(x['data'], lang) if x.get('data') else ''],
                    F(x, 'sintesi', lang), '', lang) for x in pol]
        blocks.append(('pol', items))
    nw = sorted(ed['voci'].get('notizie', []), key=lambda x: str(x.get('data', '')), reverse=True)
    if nw:
        items = [li(F(x, 't', lang), x.get('url'), [x.get('fonte', ''), fdate(x['data'], lang) if x.get('data') else ''], '', '', lang) for x in nw]
        blocks.append(('news', items))
    out = ''
    for k, items in blocks:
        out += '<div class="panel arch-sec"><h3>%s <span class="tag">%d %s</span></h3><ul class="arch-list">%s</ul></div>' % (
            T[k], len(items), T['items'], ''.join(items))
    return out


def shell(lang, key, title, desc, urls, main_html, updated):
    """Pagina statica con intestazione, sfondo e piè di pagina del sito, senza lo script dell'app."""
    s = head(SRC, lang, key, title, desc, urls)
    a = s.index('<main id="app">')
    b = s.index('</main>') + len('</main>')
    s = s[:a] + '<main id="app">' + main_html + '</main>' + s[b:]
    body, tail = split_script(s)
    body = body_links(body, lang)
    other = 'it' if lang == 'en' else 'en'
    btn_re = r'<button class="lang" id="lang"[^>]*>[A-Z]{2}</button>'
    body = re.sub(btn_re, '<a class="lang" id="lang" href="%s" hreflang="%s" aria-label="%s">%s</a>' % (
        urls[other], other, 'Passa all\'italiano' if lang == 'en' else 'Switch to English', other.upper()), body, count=1)
    body = body.replace('<p id="f-u"></p>', '<p id="f-u">%s%s</p>' % (L10N[lang]['upd'], fdate(updated, lang)), 1)
    body = body.replace('</head>', jsonld_page(lang, key, title, desc, urls, {'crumb_archive': urls[lang] != RT[lang]['archive']}) + feed_links(lang) + ARCH_CSS + '\n</head>', 1)
    # script minimo: logo animato e sfondo, presi dallo script del sito
    js = tail[len('<script>'):tail.index('</script>')]
    start = js.index("const LG=")
    end = js.index("if(!RM)requestAnimationFrame(loop);") + len("if(!RM)requestAnimationFrame(loop);")
    mini = "<script>\n{\nconst $=id=>document.getElementById(id);\n" + js[start:end] + "\n}\n</script>\n</body>\n</html>\n"
    return body + mini


def archive_pages(arch, updated):
    pages = {}
    eds = sorted(arch['edizioni'], key=lambda e: e['data'], reverse=True)
    for lang in RT:
        T = L10N[lang]
        other = 'it' if lang == 'en' else 'en'
        # indice
        rows = []
        for ed in eds:
            n = sum(len(v) for v in ed['voci'].values())
            rows.append('<li><h4><a href="%s">%s</a></h4><p class="meta">%d %s</p></li>' % (ed_path(ed, lang), E(ed_title(ed, lang)), n, T['items']))
        main = ('<section class="page"><div class="wrap ph"><div class="kick">%s</div><h2>%s</h2><p>%s</p></div>'
                '<div class="wrap"><div class="panel"><ul class="arch-list">%s</ul></div>'
                '<div class="arch-nav"><a class="chip" href="%s">%s</a></div></div><div class="band"></div></section>') % (
            T['kick'], T['arch_h'], T['arch_p'], ''.join(rows), RT[lang]['home'], T['live'])
        title = TITLE[lang]['archive'] + ' · ' + SITENAME[lang]
        pages[RT[lang]['archive']] = shell(lang, 'archive', title, DESC[lang]['archive'], {l: RT[l]['archive'] for l in RT}, main, updated)
        # singole rilevazioni
        for ed in eds:
            checks = [F(v, 'testo', lang) for v in ed.get('verifiche', [])]
            intro = ''.join('<p>%s</p>' % E(c) for c in checks)
            counts = []
            for k, lab in (('sociali', 'soc'), ('schede', 'fis'), ('documenti', 'pol'), ('notizie', 'news')):
                if ed['voci'].get(k):
                    counts.append('%s %d' % (T[lab].lower() if lang == 'it' else T[lab].lower(), len(ed['voci'][k])))
            desc = ('%s. %s: %s.' % (ed_title(ed, lang), 'Not Yet, osservatorio sociotecnico sui futuri quantistici' if lang == 'it'
                                     else 'Not Yet, sociotechnical observatory on quantum futures', ', '.join(counts)))
            main = ('<section class="page"><div class="wrap ph"><div class="kick"><a href="%s" style="color:inherit;text-decoration:none">%s</a></div><h2>%s</h2>%s</div>'
                    '<div class="wrap">%s<div class="arch-nav"><a class="chip" href="%s">%s</a><a class="chip" href="%s">%s</a></div></div>'
                    '<div class="band"></div></section>') % (
                RT[lang]['archive'], T['kick'], E(ed_title(ed, lang)),
                ('<h3 style="margin-top:22px;font-size:17px;color:var(--ink)">%s</h3>%s' % (T['checks'], intro)) if intro else '',
                ed_sections(ed, lang), RT[lang]['archive'], T['all'], RT[lang]['home'], T['live'])
            title = ed_title(ed, lang) + ' · ' + TITLE[lang]['archive'] + ' · ' + SITENAME[lang]
            pages[ed_path(ed, lang)] = shell(lang, 'archive', title, desc, {l: ed_path(ed, l) for l in RT}, main, updated)
    return pages


def snapshot():
    d, p, n = load('data.json'), load('policy.json'), load('news.json')
    return {'sociali': d.get('sociali', []), 'schede': d.get('schede', []),
            'documenti': p.get('documenti', []), 'notizie': n.get('notizie', []), 'verifiche': d.get('verifiche', [])}


def add_edition(arch, date):
    snap = snapshot()
    seen = arch.setdefault('visti', {})
    voci = {}
    for k in ('sociali', 'schede', 'documenti', 'notizie'):
        ids = set(seen.get(k, []))
        new = [x for x in snap[k] if x.get('id') and x['id'] not in ids]
        if new:
            voci[k] = new
        seen[k] = sorted(ids | {x['id'] for x in snap[k] if x.get('id')})
    prev = max([e['data'] for e in arch['edizioni']] or ['0000'])
    ver = [v for v in snap['verifiche'] if prev < v.get('data', '') <= date]
    arch['edizioni'] = [e for e in arch['edizioni'] if e['data'] != date]
    arch['edizioni'].append({'data': date, 'voci': voci, 'verifiche': ver})
    return arch


# ---------------------------------------------------------------- costruzione

def write(rel, content, binary=False):
    path = os.path.join(OUT, rel.strip('/'), 'index.html') if rel.endswith('/') else os.path.join(OUT, rel.lstrip('/'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb' if binary else 'w', **({} if binary else {'encoding': 'utf-8'})) as f:
        f.write(content)


def main():
    arch_path = os.path.join(SITO, 'archivio.json')
    arch = json.load(open(arch_path, encoding='utf-8')) if os.path.exists(arch_path) else {'edizioni': [], 'visti': {}}
    if '--edizione' in sys.argv:
        date = sys.argv[sys.argv.index('--edizione') + 1]
        datetime.date.fromisoformat(date)
        add_edition(arch, date)
        with open(arch_path, 'w', encoding='utf-8') as f:
            json.dump(arch, f, ensure_ascii=False, indent=1)
    updated = load('data.json').get('aggiornato', datetime.date.today().isoformat())

    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for lang in RT:
        for page in PAGES:
            write(RT[lang][page], section_page(lang, page))
    pages = archive_pages(arch, updated)
    for path, content in pages.items():
        write(path, content)
    for f in os.listdir(os.path.join(SITO, 'assets')):
        shutil.copy(os.path.join(SITO, 'assets', f), os.path.join(OUT, f))
    for f in DATA_FILES:
        shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))
    write('CNAME', 'www.notyetquantum.eu\n')
    write('.nojekyll', '')
    nf = SRC.replace('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex">', 1)
    write('404.html', head(nf, 'en', 'home', 'Page not found · ' + SITENAME['en'], DESC['en']['home'], {'en': '/', 'it': '/it/'})
          .replace("const loc=f=>fetch(f,", "const loc=f=>fetch('/'+f,", 1))

    # feed RSS dell'archivio
    for lang in RT:
        T = L10N[lang]
        items = []
        for ed in sorted(arch['edizioni'], key=lambda e: e['data'], reverse=True)[:30]:
            u = SITE + ed_path(ed, lang)
            dt = datetime.datetime.fromisoformat(ed['data']).replace(hour=9).strftime('%a, %d %b %Y %H:%M:%S +0100')
            n_ = sum(len(v) for v in ed['voci'].values())
            summ = ' '.join(F(v, 'testo', lang) for v in ed.get('verifiche', [])) or '%d %s' % (n_, T['items'])
            items.append('<item><title>%s</title><link>%s</link><guid>%s</guid><pubDate>%s</pubDate><description>%s</description></item>'
                         % (E(ed_title(ed, lang)), u, u, dt, E(summ)))
        rss = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
               '<title>%s</title><link>%s</link><description>%s</description><language>%s</language>'
               '<atom:link href="%s" rel="self" type="application/rss+xml"/>%s</channel></rss>\n') % (
            E(TITLE[lang]['archive'] + ' · ' + SITENAME[lang]), SITE + RT[lang]['archive'], E(DESC[lang]['archive']),
            lang, SITE + RT[lang]['archive'] + 'feed.xml', ''.join(items))
        write(RT[lang]['archive'] + 'feed.xml', rss)
    llms = ['# Not Yet · Sociotechnical Observatory on Quantum Futures', '',
            '> ' + DESC['en']['home'], '',
            'Bilingual site (English and Italian). Data are updated every Friday and published as open JSON files.', '',
            '## Sections']
    for page in PAGES:
        llms.append('- [%s](%s): %s' % (TITLE['en'][page] or 'Home', SITE + RT['en'][page], DESC['en'][page]))
    llms += ['', '## Data', '']
    for f in DATA_FILES[:4]:
        llms.append('- [%s](https://raw.githubusercontent.com/Suania8/notyetquantum-data/main/%s)' % (f, f))
    llms += ['', '## Archive', '', '- [Weekly updates](%s)' % (SITE + RT['en']['archive'])]
    write('llms.txt', '\n'.join(llms) + '\n')

    # sitemap
    urls = []
    def entry(paths, lastmod, prio):
        for lang in RT:
            alts = ''.join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l, SITE + paths[l]) for l in RT)
            alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (SITE + paths['en'])
            urls.append('  <url>\n    <loc>%s</loc>%s\n    <lastmod>%s</lastmod>\n    <priority>%s</priority>\n  </url>'
                        % (SITE + paths[lang], alts, lastmod, prio))
    for page in PAGES:
        entry({l: RT[l][page] for l in RT}, updated, '1.0' if page == 'home' else '0.8')
    entry({l: RT[l]['archive'] for l in RT}, updated, '0.6')
    for ed in arch['edizioni']:
        entry({l: ed_path(ed, l) for l in RT}, ed['data'], '0.5')
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(urls) + '\n</urlset>\n')
    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print('docs/ ricostruita: %d file, %d rilevazioni in archivio' % (n, len(arch['edizioni'])))


if __name__ == '__main__':
    main()
