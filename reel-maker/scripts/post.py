"""Check the post that goes with the reel: post.txt in the reel folder.

  python post.py <reel folder>

post.txt has one line each for:  search:  title:  caption:  hashtags:  alt:
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tells import tells
root = sys.argv[1]; read = lambda f: open(os.path.join(root, f), encoding='utf8').read()
if not os.path.exists(os.path.join(root, 'post.txt')): sys.exit('There is no post.txt in the reel folder yet.')
P = {k.lower(): v.strip() for k, v in re.findall(r'^(\w+):[ \t]*(.*)$', read('post.txt'), re.M)}
norm = lambda t: ' '.join(re.sub(r'[^a-z0-9]+', ' ', t.lower()).split())
has = lambda text: f' {norm(P.get("search", ""))} ' in f' {norm(text)} '
found = [f'{k}: is missing' for k in ('search', 'title', 'caption', 'hashtags', 'alt') if not P.get(k)]
if P.get('search'):
    if not has(read('script.txt')): found.append('script: the search phrase is never said out loud')
    if not has(P.get('title', '')): found.append('title: leave the search phrase in it')
    if not has(P.get('caption', '')[:125]): found.append('caption: put the search phrase near the start')
if not 3 <= len(re.findall(r'#\w+', P.get('hashtags', ''))) <= 5: found.append('hashtags: use three to five that are about this subject')
for k in ('title', 'caption', 'alt'):
    for why in tells(P.get(k, '')): found.append(f'{k}: sounds machine-written ({why})')
print('\n'.join(found) if found else 'Post is ready.'); sys.exit(1 if found else 0)
