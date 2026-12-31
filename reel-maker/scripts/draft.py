"""Turn script.txt into a whole reel you can watch, with no code and no recording.

  python draft.py <reel folder> [--force]

Writes reel.js (one line per scene, edit it freely) and, if there is no voice yet, estimated word times.
Put *stars* round the word you want huge. A cut-out saved as img/line2.png is used in scene 2.
An existing reel.js is left alone unless you say --force. Real word times are never overwritten.
"""
import sys, os, re, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import palette
src = open(os.path.join(here, 'words.py'), encoding='utf8').read(); ns = {'re': re}
exec(src[src.index('ONES ='):src.index('# end of helpers')], ns)
root = sys.argv[1]; P = lambda *a: os.path.join(root, *a)
read = lambda f: open(P(f), encoding='utf8').read() if os.path.exists(P(f)) else ''
lines = [l.strip() for l in read('script.txt').splitlines() if l.strip()]
if not lines: sys.exit('script.txt is empty. Write one spoken line per row first.')
SMALL = set('a an and are as at be but by do for from if in is it its of on or so that the then this to up was we with you your not'.split())
def star(line):
    if '*' in line: return line
    t = line.split(); good = [i for i, w in enumerate(t) if ns['clean'](w) and ns['clean'](w) not in SMALL] or [len(t) - 1]
    i = max(good, key=lambda i: (len(re.sub(r'\W', '', t[i])), i)); t[i] = f'*{t[i]}*'; return ' '.join(t)
old = read('words.js')
if not old.strip() or old.strip() == 'window.WORDS={};' or old.startswith('// estimated'):
    W = {}
    for n, line in enumerate(lines, 1):
        said = ns['clean'](line).split(); W[n] = {'d': round(len(said) / 2.4 + .3, 2), 'w': [[q, round(.1 + j / 2.4, 2)] for j, q in enumerate(said)]}
    open(P('words.js'), 'w', encoding='utf8').write('// estimated, no voice yet\nwindow.WORDS=' + json.dumps(W) + ';\n'); print('Word times are estimates until you add a voice (split.py).')
if 'window.PALETTE=' not in read('settings.js'): palette.use(root, [palette.suggest(lines, 1)[0]])
if read('reel.js') and '--force' not in sys.argv: sys.exit('reel.js is already there, so I left it. Add --force to replace it.')
scenes = [dict(text=star(l), layout=('high', 'middle', 'low')[i % 3], **({'img': f'line{i + 1}'} if os.path.exists(P('img', f'line{i + 1}.png')) else {})) for i, l in enumerate(lines)]
open(P('reel.js'), 'w', encoding='utf8').write('auto([\n' + ''.join(' ' + json.dumps(s, ensure_ascii=False) + ',\n' for s in scenes) + ']);\n')
print(f'reel.js written: {len(scenes)} scenes. Next: node render.mjs <reel> info, then sheet or draft.')
