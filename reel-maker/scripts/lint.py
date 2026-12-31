"""Check script.txt before anybody records it.

  python lint.py <reel folder>
"""
import sys, os, re
root = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from tells import tells
CLAIM = r'\d|%|\b(stud(y|ies)|research|scientists?|experts?|proven|statistics?|on average|most people|percent|times (more|less|faster))\b'
sourced = set()                     # sources.txt:  line | claim | who | https://... | date checked     or:  line | own view
src_file = os.path.join(root, 'sources.txt')
if os.path.exists(src_file):
    for row in open(src_file, encoding='utf8'):
        c = [x.strip() for x in row.split('|')]
        if c[0].isdigit() and len(c) > 1 and (c[1].lower() == 'own view' or (len(c) >= 5 and c[3].startswith('https://') and all(c[1:5]))): sourced.add(int(c[0]))
src = open(os.path.join(here, 'words.py'), encoding='utf8').read(); ns = {'re': re}
exec(src[src.index('ONES ='):src.index('# end of helpers')], ns)
lines = [l.strip() for l in open(os.path.join(root, 'script.txt'), encoding='utf8') if l.strip()]
found = []; total = 0
for i, line in enumerate(lines, 1):
    n = len(ns['clean'](line).split()); total += n
    for why in tells(line): found.append(f'line {i}: sounds machine-written ({why})')
    if i not in sourced and re.search(CLAIM, line, re.I): found.append(f'line {i}: a factual claim needs a source in sources.txt, or mark it "own view"')
    if n >= 12: found.append(f'line {i}: {n} words when read aloud, keep it under 12')
    for y in re.findall(r'(?<![£$€\d.,])\b(?:1[1-9]|20)\d\d(?:s\b|\b)(?![.,]\d)', line): found.append(f'line {i}: write {y} in words, the way you will say it')
    for c in sorted(set(re.findall(r'[&+=#@~/]', line))): found.append(f'line {i}: write "{c}" as the word you will say')
    odd = sorted({c for c in line if c.isalpha() and not c.isascii()})
    if odd: found.append(f'line {i}: {" ".join(odd)} will confuse the word timing, use plain letters')
secs = total / 2.4 + .35 * len(lines)        # a calm reading pace plus the pause between lines; an estimate
if not 20 <= secs <= 30: found.append(f'about {secs:.0f} seconds when read, aim for 20 to 30')
print('\n'.join(found) if found else f'Script looks fine: {len(lines)} lines, about {secs:.0f} seconds.')
sys.exit(1 if found else 0)
