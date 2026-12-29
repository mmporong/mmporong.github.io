# Builds the static pages from apps.json.
#   python build.py                      pages only
#   python build.py fonts <folder>       cut the two font files in that folder again (needed when a cover question changes)
#   python build.py icon <id> <png>      make the cover picture of an app from its square icon
import html
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
SITE = 'https://mmporong.github.io/'
MAIL = 'mmporong@gmail.com'
ADS = 'google.com, pub-6901180819119538, DIRECT, f08c47fec0942fa0\n'
APPS = json.loads((HERE / 'apps.json').read_text(encoding='utf8'))
FONT = {'en': 'Black Han Sans', 'ko': 'Black Han Sans', 'ja': 'Dela Gothic One'}
FILE = {'Black Han Sans': 'BlackHanSans', 'Dela Gothic One': 'DelaGothicOne'}
SAY = {
    'en': dict(lang='English', title='Hardboiled Express: phone apps from one odd question',
               head='We make phone apps. Each one starts with an odd question.', play='Get it on Google Play', apple='Download on the App Store',
               about='About {}', soon='Every app here is on Google Play. iPhone versions are coming out one by one.', write='Questions, bugs, odd questions of your own:', fonts='Font licenses'),
    'ko': dict(lang='한국어', title='하드보일드 익스프레스: 엉뚱한 질문에서 시작한 앱',
               head='엉뚱한 질문 하나에서 시작해 휴대폰 앱을 만듭니다.', play='Google Play에서 받기', apple='App Store에서 받기',
               about='{} 소개', soon='모두 Google Play에 있습니다. 아이폰용도 하나씩 나오고 있습니다.', write='문의, 고칠 곳, 떠오른 엉뚱한 질문은 여기로:', fonts='글꼴 라이선스'),
    'ja': dict(lang='日本語', title='Hardboiled Express: ちょっと変な問いから生まれたアプリ',
               head='ちょっと変な問いから、スマホアプリをつくっています。', play='Google Playで手に入れる', apple='App Storeからダウンロード',
               about='{}について', soon='すべてGoogle Playで公開中です。iPhone版も順番に公開しています。', write='お問い合わせ、不具合、変な問いはこちらへ:', fonts='フォントのライセンス'),
}


def named(a, lang): return a.get('names', {}).get(lang, a['name'])
def folder(lang): return '' if lang == 'en' else f'{lang}/'


def page(lang, title, body, desc, path, up, extra=''):
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{folder(l)}">' for l in SAY) if path is not None and not extra else ''
    canon = f'<link rel="canonical" href="{SITE}{path}">' if path is not None else ''
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}img/yesternow.webp">
{canon}{alts}
<link rel="icon" href="{up}img/mark.png">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
{body}
</body>
</html>
'''


def home(lang):
    t, up = SAY[lang], '' if lang == 'en' else '../'
    turn = ''.join(f'<li><a href="{up}{folder(l)}" lang="{l}" hreflang="{l}"{" aria-current=page" if l == lang else ""}>{SAY[l]["lang"]}</a></li>' for l in SAY)
    books = ''
    for a in APPS:
        ask, line = a[lang]
        name, store = html.escape(named(a, lang)), f'https://play.google.com/store/apps/details?id={a["package"]}&hl={lang}'
        get = f'<a href="{store}">{t["play"]}</a>' + (f'<a href="{a["apple"]}">{t["apple"]}</a>' if a['apple'] else '')
        books += f'''
<li class="app" style="--top:{a['top']};--spine:{a['spine']}">
<a class="book" href="/{a['id']}/" aria-label="{html.escape(t['about'].format(named(a, lang)))}"><span class="spine" aria-hidden="true">{name}</span><span class="front"><span class="ask">{html.escape(ask)}</span><img src="{up}img/{a['id']}.webp" width="480" height="480" alt=""></span></a>
<h2>{name}</h2>
<p>{html.escape(line)}</p>
<p class="get">{get}</p>
</li>'''
    body = f'''<header>
<a class="mark" href="{up or './'}">Hardboiled Express</a>
<nav aria-label="Language"><ul>{turn}</ul></nav>
</header>
<main>
<h1>{t['head']}</h1>
<ul class="shelf">{books}
</ul>
<p class="soon">{t['soon']}</p>
</main>
<footer>
<p>{t['write']} <a href="mailto:{MAIL}">{MAIL}</a></p>
<p>© 2026 Hardboiled Express <a href="{up}font/OFL.txt">{t['fonts']}</a></p>
</footer>'''
    return page(lang, t['title'], body, t['head'], folder(lang), up)


def fonts(source):
    from fontTools import subset
    for name, langs in (('Black Han Sans', ('en', 'ko')), ('Dela Gothic One', ('ja',))):
        text = 'Hardboiled Express' + ''.join(a['name'] + ''.join(named(a, l) + a[l][0] for l in langs) for a in APPS)
        path = next(Path(source).glob(f'*{FILE[name]}-Regular.ttf'))
        opt = subset.Options(flavor='woff2', layout_features=['*'], notdef_outline=True)
        font = subset.load_font(str(path), opt)
        cut = subset.Subsetter(opt)
        cut.populate(text=text)
        cut.subset(font)
        subset.save_font(font, str(HERE / f'font/{FILE[name]}.woff2'), opt)
        missing = {c for c in text if ord(c) not in font.getBestCmap() and not c.isspace()}
        print(name, (HERE / f'font/{FILE[name]}.woff2').stat().st_size, 'bytes', 'missing: ' + ''.join(sorted(missing)) if missing else '')
    lic = [p.read_text(encoding='utf8').strip() for p in sorted(Path(source).glob('*OFL.txt'))]
    (HERE / 'font/OFL.txt').write_text(('\n\n' + '=' * 60 + '\n\n').join(lic) + '\n', encoding='utf8', newline='\n')


def write(path, text):
    out = HERE / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf8', newline='\n')


if sys.argv[1:2] == ['fonts']: fonts(sys.argv[2])
if sys.argv[1:2] == ['icon']: Image.open(sys.argv[3]).convert('RGB').resize((480, 480), Image.LANCZOS).save(HERE / f'img/{sys.argv[2]}.webp', quality=86, method=6)
lost = [a['id'] for a in APPS if not (HERE / f'img/{a["id"]}.webp').exists()]
if lost: sys.exit(f'no cover picture for {", ".join(lost)}: python build.py icon <id> <png>')
for lang in SAY: write(f'{folder(lang)}index.html', home(lang))
write('404.html', page('en', 'Hardboiled Express: page not found', '<header><a class="mark" href="/">Hardboiled Express</a></header>\n<main><h1>There is no page here.</h1>\n<p><a href="/">See the apps</a></p></main>', 'Page not found', None, '/'))
write('app-ads.txt', ADS)
write('.nojekyll', '')
print('built', len(APPS), 'apps,', len(SAY), 'languages')
