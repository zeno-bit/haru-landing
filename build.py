# 소개 페이지 정적 생성: 언어마다 고정된 페이지(/, /ko/, /ja/ …) + hreflang·OG·JSON-LD·사이트맵·llms.txt
# 사용: python3 -I build.py <site: haru|ta> <저장소 폴더>
import json, os, sys, html
site, root = sys.argv[1], sys.argv[2]
def load(p):
    s = open(p).read(); return json.loads(s[s.index('{'):s.rstrip().rstrip(';').rindex('}') + 1])
CFG = {
 'haru': dict(base='https://zeno-bit.github.io/haru-landing/', appid='6766732977', data='i18n.js', category='LifestyleApplication',
              icons=['📅', '✍️', '📈', '⏳', '💻', '🔐'], logo=lambda l: 'logo.png' if l == 'ko' else 'logo-en.png',
              shot=lambda l: 'images/devices-%s.jpg' % ('ko' if l == 'ko' else 'en'), shotSize=(1440, 700), style='', privacyAlt=True),
 'ta': dict(base='https://zeno-bit.github.io/travelalbum/', appid='6849745483', data='i18n.js', category='TravelApplication',
            icons=['🧭', '🗺️', '📅', '🗓️', '🎬'], logo=lambda l: 'logo.png',
            shot=lambda l: 'images/devices-%s.jpg' % (l if l in ('ko', 'ja') else 'en'), shotSize=(1515, 816),
            style='''
    <style>
        /* 하루 랜딩과 같은 틀, 색만 TravelAlbum(앱의 초록) */
        :root { --accent: #0f7a68; }
        @media (prefers-color-scheme: dark) { :root { --accent: #4fc3ab; } }
        .hook { font-size: 1.15rem; font-weight: 600; margin-bottom: 8px; }
        .note { text-align: center; color: var(--text-soft); font-size: 0.9rem; margin-top: 32px; }
    </style>''', privacyAlt=False),
}[site]
T = load(os.path.join(root, CFG['data']))
LANGS = list(T)
HREF = {'pt': 'pt-BR'}                    # 데이터 키 → 언어 태그
OGL = {'ko': 'ko_KR', 'en': 'en_US', 'ja': 'ja_JP', 'zh-Hans': 'zh_CN', 'zh-Hant': 'zh_TW', 'de': 'de_DE', 'fr': 'fr_FR',
       'es': 'es_ES', 'it': 'it_IT', 'pt': 'pt_BR', 'ru': 'ru_RU', 'id': 'id_ID', 'ms': 'ms_MY'}
DEFAULT = 'en'                            # 맨 앞 주소(/) = 영어(x-default). 다른 언어는 /<언어>/
def path(l): return '' if l == DEFAULT else l + '/'
def url(l): return CFG['base'] + path(l)
e = lambda s: html.escape(s, quote=True)
def caps(s): return ' class="caps"' if any(c.isupper() for c in s) and s == s.upper() else ''
def clip(s, n=155):
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0].rstrip('，、,.;: ') + '…'

def page(l):
    d = T[l]; up = '' if l == DEFAULT else '../'
    title = d['name'] if site == 'haru' else '%s — %s' % (d['name'], d['subtitle'])
    desc = clip(d['subtitle'] + '. ' + d['intro']) if site == 'haru' else clip(d['hook'] + ' ' + d['intro'])
    store = 'https://apps.apple.com/app/id' + CFG['appid']
    shot = CFG['base'] + CFG['shot'](l); logo = CFG['base'] + CFG['logo'](l)
    alts = ''.join('    <link rel="alternate" hreflang="%s" href="%s">\n' % (HREF.get(x, x), url(x)) for x in LANGS)
    alts += '    <link rel="alternate" hreflang="x-default" href="%s">\n' % url(DEFAULT)
    ld = {'@context': 'https://schema.org', '@type': 'MobileApplication', 'name': d['brand'], 'alternateName': d['name'],
          'description': d['intro'], 'url': url(l), 'inLanguage': HREF.get(l, l), 'image': logo, 'screenshot': shot,
          'operatingSystem': 'iOS, iPadOS, macOS', 'applicationCategory': CFG['category'], 'downloadUrl': store,
          'installUrl': store, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
          'author': {'@type': 'Person', 'name': 'zeno'},
          'featureList': [c['h'] for c in d['cards']] + d.get('featureList', [])}
    opts = ''.join('                    <option value="%s"%s>%s</option>\n' % (path(x) or './', ' selected' if x == l else '', e(T[x]['native'])) for x in LANGS)
    cards = ''.join('''
                    <div class="feature-card">
                        <div class="feature-icon" aria-hidden="true">%s</div>
                        <h3%s>%s</h3>
                        <p>%s</p>
                    </div>''' % (i, caps(c['h']), e(c['h']), e(c['p'])) for i, c in zip(CFG['icons'], d['cards']))
    pts = ''.join('''
                        <div class="privacy-point">
                            <strong>%s</strong>
                            <span>%s</span>
                        </div>''' % (e(a), e(b)) for a, b in d['points'])
    hook = '\n                <p class="intro hook">%s</p>' % e(d['hook']) if 'hook' in d else ''
    flist = ''
    if d.get('featureList'):
        flist = '''
        <section id="feature-list">
            <div class="container">
                <h2%s>%s</h2>
                <ul class="feature-list">%s
                </ul>
            </div>
        </section>
''' % (caps(d['featuresTitle']), e(d['featuresTitle']), ''.join('\n                    <li>%s</li>' % e(x) for x in d['featureList']))
    note = '\n                <p class="note">%s</p>' % e(d['note']) if 'note' in d else ''
    w, h = CFG['shotSize']
    # 맨 앞(/) 주소: 처음 온 사람은 브라우저 언어의 페이지로 보낸다(검색 로봇은 영어라 그대로 남는다). 고른 언어는 기억한다.
    redirect = '''
        var codes = %s;
        if (!/[?&]stay/.test(location.search)) {
            var saved = null; try { saved = localStorage.getItem(KEY); } catch (e) {}
            var want = saved;
            if (!want) {
                var langs = navigator.languages || [navigator.language];
                for (var i = 0; i < langs.length && !want; i++) {
                    var t = (langs[i] || '').toLowerCase();
                    if (/^zh-(hant|tw|hk|mo)/.test(t)) want = 'zh-Hant';
                    else if (/^zh/.test(t)) want = 'zh-Hans';
                    else if (codes.indexOf(t.split('-')[0]) >= 0) want = t.split('-')[0];
                }
            }
            if (want && want !== '%s' && codes.indexOf(want) >= 0) location.replace(want + '/' + location.hash);
        }''' % (json.dumps(LANGS), DEFAULT) if l == DEFAULT else ''
    key = 'haru-lang' if site == 'haru' else 'ta-lang'
    return '''<!DOCTYPE html>
<html lang="%(lang)s">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>%(title)s</title>
    <meta name="description" content="%(desc)s">
    <link rel="canonical" href="%(url)s">
%(alts)s    <meta property="og:type" content="website">
    <meta property="og:site_name" content="%(brand)s">
    <meta property="og:title" content="%(title)s">
    <meta property="og:description" content="%(desc)s">
    <meta property="og:url" content="%(url)s">
    <meta property="og:image" content="%(shot)s">
    <meta property="og:image:width" content="%(w)d">
    <meta property="og:image:height" content="%(h)d">
    <meta property="og:locale" content="%(ogl)s">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="%(title)s">
    <meta name="twitter:description" content="%(desc)s">
    <meta name="twitter:image" content="%(shot)s">
    <meta name="apple-itunes-app" content="app-id=%(appid)s">
    <meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
    <meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
    <link rel="icon" type="image/png" href="%(up)s%(logoFile)s">
    <link rel="apple-touch-icon" href="%(up)s%(logoFile)s">
    <link rel="stylesheet" href="%(up)sstyle.css">%(style)s
    <script type="application/ld+json">%(ld)s</script>
</head>
<body>
    <header>
        <div class="container">
            <a href="%(home)s" class="logo">
                <img src="%(up)s%(logoFile)s" alt="" class="app-logo" width="32" height="32">
                <span>%(brandE)s</span>
            </a>
            <nav>
                <a href="#features" class="nav-link">%(nav_features)s</a>
                <a href="#privacy" class="nav-link">%(nav_privacy)s</a>
                <a href="%(up)sprivacy-policy.html" class="nav-link">%(nav_policy)s</a>
                <select id="lang" aria-label="Language">
%(opts)s                </select>
            </nav>
        </div>
    </header>

    <main>
        <section class="hero">
            <div class="container">
                <img src="%(up)s%(logoFile)s" alt="%(brandE)s" class="app-icon app-logo" width="128" height="128">
                <h1>%(brandE)s</h1>
                <p class="tagline">%(subtitle)s</p>%(hook)s
                <p class="intro">%(intro)s</p>
                <div class="cta-group">
                    <a href="%(store)s" class="btn btn-primary">%(cta)s</a>
                    <a href="#features" class="btn btn-secondary">%(cta2)s</a>
                </div>
                <p class="platform-note">%(platform)s</p>
                <img src="%(up)s%(shotFile)s" width="%(w)d" height="%(h)d" alt="%(shotAlt)s" class="hero-devices">
            </div>
        </section>

        <section id="features" class="alt">
            <div class="container">
                <div class="features">%(cards)s
                </div>
            </div>
        </section>
%(flist)s
        <section id="privacy"%(palt)s>
            <div class="container">
                <div class="privacy-callout">
                    <h2%(pcaps)s>%(privacyTitle)s</h2>
                    <p>%(privacyBody)s</p>
                    <div class="privacy-points">%(pts)s
                    </div>
                </div>%(note)s
            </div>
        </section>
    </main>

    <footer>
        <div class="container">
            <p>
                <a href="%(up)sprivacy-policy.html">%(policy)s</a>
                <a href="mailto:twoface4@yahoo.co.kr">%(contact)s</a>
            </p>
            <p style="margin-top: 16px;">© 2026 zeno. All rights reserved.</p>
        </div>
    </footer>

    <script>
    (function () {
        var KEY = '%(key)s';%(redirect)s
        var sel = document.getElementById('lang');
        sel.addEventListener('change', function () {
            var v = sel.value, code = v === './' ? '%(default)s' : v.replace('/', '');
            try { localStorage.setItem(KEY, code); } catch (e) {}
            location.href = '%(up)s' + (v === './' ? '?stay' : v);
        });
    })();
    </script>
</body>
</html>
''' % dict(lang=HREF.get(l, l), title=e(title), desc=e(desc), url=url(l), alts=alts, brand=e(d['brand']), brandE=e(d['brand']),
           shot=shot, w=w, h=h, ogl=OGL[l], appid=CFG['appid'], up=up, logoFile=CFG['logo'](l), style=CFG['style'],
           ld=json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'), home=url(l),
           nav_features=e(d['nav_features']), nav_privacy=e(d['nav_privacy']), nav_policy=e(d['nav_policy']), opts=opts,
           subtitle=e(d['subtitle']), hook=hook, intro=e(d['intro']), store=store, cta=e(d['cta']), cta2=e(d['cta2']),
           platform=e(d['platform']), shotFile=CFG['shot'](l), shotAlt=e(d['brand'] + ' — ' + d['subtitle']), cards=cards,
           flist=flist, palt=' class="alt"' if CFG['privacyAlt'] else '', pcaps=caps(d['privacyTitle']),
           privacyTitle=e(d['privacyTitle']), privacyBody=e(d['privacyBody']), pts=pts, note=note, policy=e(d['policy']),
           contact=e(d['contact']), key=key, redirect=redirect, default=DEFAULT)

for l in LANGS:
    p = os.path.join(root, path(l), 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(page(l))
# 사이트맵(언어끼리 서로 가리킨다)
alts = ''.join('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>\n' % (HREF.get(x, x), url(x)) for x in LANGS) + \
       '    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n' % url(DEFAULT)
open(os.path.join(root, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + ''.join('  <url>\n    <loc>%s</loc>\n%s  </url>\n' % (url(l), alts) for l in LANGS)
    + '  <url>\n    <loc>%sprivacy-policy.html</loc>\n  </url>\n</urlset>\n' % CFG['base'])
# AI가 읽는 요약(llms.txt): 영어 + 한국어
def llm(l):
    d = T[l]; out = ['## %s' % d['name'], '', d['subtitle'] + '. ' + d['intro'], '']
    out += ['- **%s**: %s' % (c['h'].capitalize() if c['h'].isupper() else c['h'], c['p']) for c in d['cards']]
    out += ['- %s' % x for x in d.get('featureList', [])]
    out += ['', '**%s**: %s' % (d['privacyTitle'].capitalize() if d['privacyTitle'].isupper() else d['privacyTitle'], d['privacyBody']), '']
    out += ['- %s: %s' % (a, b) for a, b in d['points']]
    return '\n'.join(out)
en = T['en']
open(os.path.join(root, 'llms.txt'), 'w').write('\n'.join([
    '# %s' % en['brand'], '', '> %s. %s' % (en['subtitle'], en['intro']), '',
    '- App Store: https://apps.apple.com/app/id%s' % CFG['appid'],
    '- Platforms: %s' % en['platform'],
    '- Privacy policy: %sprivacy-policy.html' % CFG['base'],
    '- Languages: ' + ', '.join('[%s](%s)' % (T[x]['native'], url(x)) for x in LANGS), '',
    llm('en'), '', llm('ko'), '']))
print(site, '페이지', len(LANGS), '·', ', '.join(path(l) or '/' for l in LANGS))
