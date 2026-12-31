"""Use any Google Font in a reel. The files are downloaded once into <reel>/fonts, so rendering needs no internet.

  python fonts.py suggest [words about the reel ...]
  python fonts.py use <reel folder> "Playfair Display" ["DM Sans"]     huge word first, then the small text
  python fonts.py use <reel folder> default                            back to the built-in pair

With one name, only the huge word changes. Names are written exactly as on fonts.google.com.
"""
import sys, os, re, urllib.request, urllib.parse, urllib.error
PAIRS = [('Playfair Display', 'DM Sans', 'fashion beauty luxury story books history art'),
         ('Bebas Neue', 'Inter', 'sport bold launch news fitness gaming work'),
         ('Fraunces', 'Work Sans', 'coffee food craft home garden warm vintage'),
         ('Space Grotesk', 'IBM Plex Sans', 'tech software science study focus money'),
         ('Lora', 'Atkinson Hyperlegible', 'health wellbeing calm learning access dyslexia explain')]
def get(url):   # a plain client name makes Google send .ttf files
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'reel-maker'}), timeout=60) as r: return r.read()

def variant(name, italic, weights):
    """The first of these weights that the font has, as a .ttf address, or None."""
    for weight in weights:
        q = f'family={urllib.parse.quote_plus(name)}:ital,wght@{int(italic)},{weight}'
        try: css = get('https://fonts.googleapis.com/css2?' + q).decode()
        except urllib.error.HTTPError as e:
            if e.code == 400: continue
            raise
        m = re.search(r'url\((https://fonts\.gstatic\.com/[^)]+\.ttf)\)', css)
        if m: return m[1]

def save(reel, name, url):
    f = f'fonts/{re.sub(r"[^A-Za-z0-9]", "", name)}-{url.rsplit("/", 1)[1]}'
    if not os.path.exists(os.path.join(reel, f)):
        data = get(url); open(os.path.join(reel, f), 'wb').write(data)
    return f

def faces(reel, name, wanted):
    """wanted: (name the engine uses, its style, its weight, try italic, weights to try). Rules later in the page win."""
    out = []
    for family, style, weight, italic, weights in wanted:
        url = (italic and variant(name, True, weights)) or variant(name, False, weights)
        if not url: sys.exit(f'Google Fonts has no usable font called "{name}". Check the spelling on fonts.google.com.')
        out.append(f'@font-face{{font-family:{family};font-style:{style};font-weight:{weight};src:url({save(reel, name, url)})}}')
    return out

def use(reel, names):
    if not os.path.isdir(reel) or not os.path.exists(os.path.join(reel, 'index.html')): sys.exit(f'{reel} is not a reel folder. Make one with new_reel.sh.')
    css = []
    if names != ['default']:
        for n in names:
            if not re.fullmatch(r'[A-Za-z0-9 ]{2,60}', n): sys.exit(f'"{n}" is not a font name. Letters, numbers and spaces only.')
        os.makedirs(os.path.join(reel, 'fonts'), exist_ok=True)
        try:
            css = faces(reel, names[0], [('IS', 'italic', 400, True, [400]), ('IS', 'normal', 400, False, [400])])
            if len(names) > 1: css += faces(reel, names[1], [('"Inter Display"', 'normal', 600, False, [600, 500, 700, 400]), ('"Inter Display"', 'normal', 900, False, [900, 800, 700, 400])])
        except urllib.error.URLError as e:
            sys.exit(f'Could not reach Google Fonts ({e}). Allow fonts.googleapis.com and fonts.gstatic.com, then run this again.')
    open(os.path.join(reel, 'fonts.css'), 'w', encoding='utf8').write('\n'.join(css) + '\n')
    page = os.path.join(reel, 'index.html'); html = open(page, encoding='utf8').read()
    if 'href="fonts.css"' not in html: open(page, 'w', encoding='utf8').write(html.replace('</style>', '</style><link rel=stylesheet href="fonts.css">', 1))
    print('Built-in fonts.' if not css else f'Saved: huge word {names[0]}, small text {names[1] if len(names) > 1 else "unchanged"}.')

if __name__ == '__main__':
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ('', [])
    if cmd == 'suggest':
        want = set(' '.join(args).lower().split())
        for huge, text, _ in sorted(PAIRS, key=lambda p: -len(want & set(p[2].split())))[:3]: print(f'"{huge}" "{text}"')
    elif cmd == 'use' and len(args) in (2, 3): use(args[0], args[1:])
    else: sys.exit(__doc__)
