"""Genera le pagine statiche per sezione e lingua a partire da index.html.
Uso: python3 gen.py  -> scrive la cartella build/ pronta per il caricamento."""
import html, json, os, re, shutil, datetime

SITE = 'https://www.notyetquantum.eu'
SRC = open('index.html', encoding='utf-8').read()
PAGES = ['home', 'policy', 'data', 'news', 'briefing', 'toolkit', 'approach', 'about']
RT = {
    'en': {'home': '/', 'policy': '/policy/', 'data': '/data/', 'news': '/news/', 'briefing': '/briefing/',
           'toolkit': '/toolkit/', 'approach': '/why-sociology/', 'about': '/initiative/'},
    'it': {'home': '/it/', 'policy': '/it/politiche/', 'data': '/it/dati/', 'news': '/it/notizie/',
           'briefing': '/it/briefing/', 'toolkit': '/it/toolkit/', 'approach': '/it/perche-la-sociologia/',
           'about': '/it/iniziativa/'},
}
SITENAME = {'en': 'Not Yet · Sociotechnical Observatory on Quantum Futures',
            'it': 'Not Yet · Osservatorio sociotecnico sui futuri quantistici'}
TITLE = {
    'en': {'home': '', 'policy': 'Quantum policy', 'data': 'Data', 'news': 'News', 'briefing': 'Science briefing',
           'toolkit': 'Toolkit', 'approach': 'Why sociology', 'about': 'The initiative'},
    'it': {'home': '', 'policy': 'Politiche quantistiche', 'data': 'Dati', 'news': 'Notizie',
           'briefing': 'Briefing scientifico', 'toolkit': 'Toolkit', 'approach': 'Perché la sociologia',
           'about': "L'iniziativa"},
}
DESC = {
    'en': {
        'home': 'Not Yet is a sociotechnical observatory on quantum futures. Every week it follows quantum technology policy, news, research and dated promises through the Science and Technology Studies lens. Conceived and led by Suania Acampa.',
        'policy': 'European, national and international quantum technology strategies, laws and statements, on a map and a timeline, read through the frames they use to describe the quantum future.',
        'data': 'Public investment, commitments and patents in quantum technologies, with the dated promises of governments and companies and the distance between observed figures and projections.',
        'news': 'Weekly quantum technology news from Europe, Italy and the world, organised by priority issues and coded by narrative register, stabilisation and type of evidence.',
        'briefing': 'A weekly briefing on new social science research on quantum and emerging technologies, followed by key results in quantum key distribution, fault tolerant computing and sensing.',
        'toolkit': 'Interactive tools for a sociological reading of quantum technologies: the expectations barometer, the promise horizon, the quadruple helix and a critical reader for any news item.',
        'approach': 'Why sociology should study quantum technologies now, while choices about who will control them and whom they will serve are still open. A plain language introduction.',
        'about': 'Not Yet is an independent research initiative conceived and led by sociologist Suania Acampa, born from the post-doc project Tales of the Future at the University of Naples Federico II.',
    },
    'it': {
        'home': "Not Yet è un osservatorio sociotecnico sui futuri quantistici. Ogni settimana segue politiche, notizie, ricerca e promesse datate sulle tecnologie quantistiche con lo sguardo degli Science and Technology Studies. Ideato e diretto da Suania Acampa.",
        'policy': "Strategie, leggi e dichiarazioni europee, nazionali e internazionali sulle tecnologie quantistiche, su mappa e linea del tempo, lette attraverso i frame con cui raccontano il futuro quantistico.",
        'data': "Investimenti pubblici, impegni e brevetti nelle tecnologie quantistiche, con le promesse datate di governi e imprese e la distanza fra cifre osservate e proiezioni.",
        'news': "Le notizie della settimana sulle tecnologie quantistiche dall'Europa, dall'Italia e dal mondo, ordinate per temi prioritari e codificate per registro narrativo, stabilizzazione e tipo di fonte.",
        'briefing': "Il briefing settimanale sulle nuove ricerche di scienze sociali sulle tecnologie quantistiche ed emergenti, seguito dai principali risultati su distribuzione quantistica delle chiavi, calcolo fault tolerant e sensing.",
        'toolkit': "Strumenti interattivi per una lettura sociologica delle tecnologie quantistiche: il barometro delle aspettative, l'orizzonte delle promesse, la quadrupla elica e un lettore critico per ogni notizia.",
        'approach': "Perché la sociologia deve occuparsi adesso delle tecnologie quantistiche, mentre le scelte su chi le controllerà e a chi serviranno sono ancora aperte. Una spiegazione in parole semplici.",
        'about': "Not Yet è un'iniziativa di ricerca indipendente ideata e diretta dalla sociologa Suania Acampa, nata dal progetto post-doc Tales of the Future all'Università di Napoli Federico II.",
    },
}
OG_LOCALE = {'en': ('en_GB', 'it_IT'), 'it': ('it_IT', 'en_GB')}


def attr(v):
    return html.escape(v, quote=True)


def build(lang, page):
    s = SRC
    url = SITE + RT[lang][page]
    title = (TITLE[lang][page] + ' · ' if TITLE[lang][page] else '') + SITENAME[lang]
    desc = DESC[lang][page]
    other = 'it' if lang == 'en' else 'en'

    s = s.replace('<html lang="en" class="en">', '<html lang="en" class="en">' if lang == 'en' else '<html lang="it">', 1)
    s = re.sub(r'<title>.*?</title>', '<title>' + html.escape(title) + '</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + attr(desc) + '">', s, count=1)
    alt = ('<link rel="alternate" hreflang="en" href="%s">\n<link rel="alternate" hreflang="it" href="%s">\n'
           '<link rel="alternate" hreflang="x-default" href="%s">') % (SITE + RT['en'][page], SITE + RT['it'][page], SITE + RT['en'][page])
    s = s.replace('<link rel="canonical" href="https://www.notyetquantum.eu/">', '<link rel="canonical" href="' + url + '">\n' + alt, 1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + attr(title) + '">', s, count=1)
    if page != 'home':
        s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + attr(desc) + '">', s, count=1)
    elif lang == 'it':
        s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + attr(
            "Il futuro quantistico è già qui. Le tecnologie quantistiche non ancora. Monitoraggio settimanale di politiche, notizie e ricerca sul quantum con lo sguardo degli Science and Technology Studies.") + '">', s, count=1)
    s = s.replace('<meta property="og:url" content="https://www.notyetquantum.eu/">', '<meta property="og:url" content="' + url + '">', 1)
    s = s.replace('<meta property="og:locale" content="en_GB"><meta property="og:locale:alternate" content="it_IT">',
                  '<meta property="og:locale" content="%s"><meta property="og:locale:alternate" content="%s">' % OG_LOCALE[lang], 1)
    if lang == 'it':
        s = s.replace('<meta property="og:image:alt" content="Not Yet, Sociotechnical Observatory on Quantum Futures">',
                      '<meta property="og:image:alt" content="Not Yet, Osservatorio sociotecnico sui futuri quantistici">', 1)
    # risorse con percorso assoluto, valide da ogni cartella
    for f in ('favicon.svg', 'favicon-32.png', 'apple-touch-icon.png'):
        s = s.replace('href="%s"' % f, 'href="/%s"' % f, 1)
    s = s.replace("fetch('contact.php'", "fetch('/contact.php'", 1)
    s = s.replace("const loc=f=>fetch(f,", "const loc=f=>fetch('/'+f,", 1)
    # sezione attiva visibile, le altre nascoste
    def sec(m):
        p = m.group(2)
        return '<section class="page" id="p-%s" data-p="%s"%s>' % (p, p, '' if p == page else ' hidden')
    s = re.sub(r'<section class="page" id="p-([a-z]+)" data-p="([a-z]+)"( hidden)?>', sec, s)
    # link interni reali
    def lnk(m):
        k = m.group(1)
        return 'href="%s" data-k="%s"' % (RT[lang][k], k) if k in PAGES else m.group(0)
    head_end = s.index('<script>', s.index('</main>'))
    body, tail = s[:head_end], s[head_end:]
    body = re.sub(r'href="#([a-z]+)"', lnk, body)
    if lang == 'it':
        body = body.replace('<button class="lang" id="lang" type="button" aria-label="Passa all\'italiano">IT</button>',
                            '<button class="lang" id="lang" type="button" aria-label="Switch to English">EN</button>', 1)
    s = body + tail
    # preferenza lingua coerente con l'indirizzo
    return s


def main():
    out = 'build'
    if os.path.exists(out):
        shutil.rmtree(out)
    files = []
    for lang in RT:
        for page in PAGES:
            path = RT[lang][page].strip('/')
            d = os.path.join(out, path) if path else out
            os.makedirs(d, exist_ok=True)
            fn = os.path.join(d, 'index.html')
            open(fn, 'w', encoding='utf-8').write(build(lang, page))
            files.append(fn)
    today = datetime.date.today().isoformat()
    urls = []
    for page in PAGES:
        for lang in RT:
            alts = ''.join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l, SITE + RT[l][page]) for l in RT)
            alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (SITE + RT['en'][page])
            urls.append('  <url>\n    <loc>%s</loc>%s\n    <lastmod>%s</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>%s</priority>\n  </url>'
                        % (SITE + RT[lang][page], alts, today, '1.0' if page == 'home' else '0.8'))
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(urls) + '\n</urlset>\n')
    open(os.path.join(out, 'sitemap.xml'), 'w').write(sm)
    print('\n'.join(files))


if __name__ == '__main__':
    main()
