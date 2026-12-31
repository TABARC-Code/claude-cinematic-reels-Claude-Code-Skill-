"""Write subtitles to go with the reel: out/captions.srt

  python captions.py <reel folder>

Needs out/info.json (node render.mjs <reel> info), words.js and script.txt.
"""
import sys, os, json
root = sys.argv[1]; P = lambda *a: os.path.join(root, *a); read = lambda *a: open(P(*a), encoding='utf8').read()
lines = [l.strip().replace('*', '') for l in read('script.txt').splitlines() if l.strip()]
js = read('words.js'); words = json.loads(js[js.index('=') + 1:].strip().rstrip(';')); starts = json.loads(read('out', 'info.json'))['LINES']
if len(words) != len(lines): sys.exit('script.txt and words.js do not have the same number of lines. Run split.py or words.py again.')
def stamp(t):
    ms = round(t * 1000); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
srt = ''.join(f'{i}\n{stamp(starts[i])} --> {stamp(starts[i] + words[str(i)]["d"])}\n{line}\n\n' for i, line in enumerate(lines, 1))
open(P('out', 'captions.srt'), 'w', encoding='utf8').write(srt); print('Saved', P('out', 'captions.srt'))
