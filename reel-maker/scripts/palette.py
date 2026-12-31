"""Colours for a reel: one dark, one light, one loud accent, and sometimes a middle colour.

  python palette.py suggest [words about the reel ...]     three sets that suit the topic
  python palette.py sheet <out.png> [words ...]            the same, as a picture to choose from
  python palette.py use <reel folder> <name>               save a ready-made set
  python palette.py use <reel folder> "#hex" ["#hex" ...]  save your own: one to four colours, the rest is worked out

Every text colour is checked against its background before it is offered.
"""
import sys, os, re, json, colorsys
HERE = os.path.dirname(os.path.abspath(__file__))
PALETTES = json.load(open(os.path.join(HERE, '..', 'palettes.json'), encoding='utf8'))
rgb = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
hexof = lambda c: '#' + ''.join(f'{round(max(0, min(1, x)) * 255):02X}' for x in c)
def lum(h): return sum(w * (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for w, x in zip((.2126, .7152, .0722), rgb(h)))
def contrast(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True); return (hi + .05) / (lo + .05)
def shade(h, k):                                    # k above 0 goes towards white, below 0 towards black
    return hexof([x + (1 - x) * k if k > 0 else x * (1 + k) for x in rgb(h)])
def tone(h, light, sat): 
    hue = colorsys.rgb_to_hls(*rgb(h))[0]; return hexof(colorsys.hls_to_rgb(hue, light, sat))

def scenes(p):
    """Backgrounds that can actually be read. g0 centre, g1 edge, ink for text, accent for the one huge word."""
    out = []
    for name in ('dark', 'light', 'mid'):
        if name not in p: continue
        base = p[name]; ink = max((p['dark'], p['light']), key=lambda c: contrast(c, base))
        if name == 'mid': ink = max((ink, '#000000', '#FFFFFF'), key=lambda c: contrast(c, base)) if contrast(ink, base) < 4.5 else ink
        step = -.12 if lum(ink) < lum(base) else .10      # nudge the gradient, then make sure the text survives it
        g0, g1 = base, shade(base, -.14)
        if contrast(ink, g1) < 4.5: g0, g1 = shade(base, .12), base
        if min(contrast(ink, g0), contrast(ink, g1)) < 4.5: continue
        accent = p['accent'] if min(contrast(p['accent'], g0), contrast(p['accent'], g1)) >= 3 else ink
        out.append(dict(name=name, g0=g0, g1=g1, ink=ink, accent=accent))
    return out

def from_colours(cols):
    for c in cols:
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}', c): sys.exit(f'"{c}" is not a colour. Write it like #FC75B4 (keep the quotes).')
    if not 1 <= len(cols) <= 4: sys.exit('Give one to four colours.')
    left = [c.upper() for c in cols]; p = {}
    dark = min(left, key=lum)
    if lum(dark) < .09: p['dark'] = dark; left.remove(dark)
    if left and lum(max(left, key=lum)) > .65: p['light'] = max(left, key=lum); left.remove(p['light'])
    if left:
        p['accent'] = max(left, key=lambda c: colorsys.rgb_to_hsv(*rgb(c))[1]); left.remove(p['accent'])
    if left: p['mid'] = left[0]
    seed = p.get('accent') or p.get('dark') or p.get('light')
    p.setdefault('dark', tone(seed, .11, .45)); p.setdefault('light', tone(seed, .94, .40))
    if 'accent' not in p:                              # nothing loud was given: take the opposite side of the wheel
        h = (colorsys.rgb_to_hls(*rgb(seed))[0] + .5) % 1; p['accent'] = hexof(colorsys.hls_to_rgb(h, .60, .85))
    return p

def suggest(words, n=3):
    want = set(re.findall(r'[a-z]+', ' '.join(words).lower()))
    return sorted(PALETTES, key=lambda k: -len(want & set(PALETTES[k]['mood'].split())))[:n]   # ties keep file order

def describe(name, p):
    print(f'{name}: dark {p["dark"]}  light {p["light"]}  accent {p["accent"]}' + (f'  middle {p["mid"]}' if 'mid' in p else ''))
    for s in scenes(p): print(f'    on {s["name"]:<5} text {s["ink"]}, huge word {s["accent"]}' + ('' if s['accent'] != s['ink'] else '  (accent is too faint here, use it on a shape)'))

def sheet(out, names):
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (1200, 340 * len(names)), '#FFFFFF'); d = ImageDraw.Draw(img)
    for row, name in enumerate(names):
        p = PALETTES[name]; y = row * 340
        d.text((20, y + 8), f'{row + 1}. {name}', fill='#000000', font_size=34)
        for i, s in enumerate(scenes(p)):
            x = 20 + i * 395; d.rounded_rectangle((x, y + 60, x + 375, y + 320), 22, fill=s['g0'])
            d.text((x + 28, y + 90), f'on {s["name"]}', fill=s['ink'], font_size=30)
            d.text((x + 28, y + 135), 'WORD', fill=s['accent'], font_size=96)
            d.rectangle((x + 28, y + 260, x + 120, y + 290), fill=p['accent'])
    img.save(out); print('Saved', out)

def use(reel, args):
    if len(args) == 1 and not args[0].startswith('#'):
        if args[0] not in PALETTES: sys.exit(f'No set called {args[0]}. There are: {", ".join(PALETTES)}')
        name, p = args[0], PALETTES[args[0]]
    else: name, p = 'your colours', from_colours(args)
    p = {k: v for k, v in p.items() if k != 'mood'}; data = dict(p, scenes=scenes(p))
    f = os.path.join(reel, 'settings.js'); old = open(f, encoding='utf8').read() if os.path.exists(f) else ''
    keep = [l for l in old.splitlines() if l and not l.startswith('window.PALETTE=')]
    open(f, 'w', encoding='utf8').write('\n'.join(keep + ['window.PALETTE=' + json.dumps(data) + ';']) + '\n')
    describe(name, p)

if __name__ == '__main__':
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ('', [])
    if cmd == 'suggest':
        for k in suggest(args): describe(k, PALETTES[k])
    elif cmd == 'sheet' and args: sheet(args[0], suggest(args[1:]))
    elif cmd == 'use' and len(args) > 1: use(args[0], args[1:])
    else: sys.exit(__doc__)
