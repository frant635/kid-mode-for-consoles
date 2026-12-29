#!/usr/bin/env python3
"""Downloads box art from thumbnails.libretro.com (images belong to their owners: personal use).
Usage: get_covers.py games.txt FOLDER      Then: ./scripts/install.sh FOLDER"""
import html, os, re, sys, urllib.parse, urllib.request
if len(sys.argv) != 3: sys.exit(__doc__)
S = dict(snes='Nintendo - Super Nintendo Entertainment System', nes='Nintendo - Nintendo Entertainment System', gb='Nintendo - Game Boy', gbc='Nintendo - Game Boy Color', gba='Nintendo - Game Boy Advance', md='Sega - Mega Drive - Genesis', gg='Sega - Game Gear', ps1='Sony - PlayStation', arcade='MAME')
B = 'https://thumbnails.libretro.com/'
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8'}), timeout=60).read()
def norm(x):
    x = re.sub(r'\(.*?\)|\[.*?\]', '', x).strip(); x = re.sub(r'^(.*?), The\b', r'The \1', x)
    return re.sub(r'[^a-z0-9]', '', x.replace('_', '&').lower())
idx = {}; os.makedirs(sys.argv[2], exist_ok=True); missing = []; n = 0
for l in open(sys.argv[1], encoding='utf8'):
    l = l.strip()
    if not l or l.startswith('#'): continue
    s, _, f = l.partition('/'); b = os.path.splitext(f)[0]; o = os.path.join(sys.argv[2], '%s__%s.jpg' % (s, b))
    if os.path.exists(o): n += 1; continue
    base = B + urllib.parse.quote(S[s]) + '/Named_Boxarts/'
    if s not in idx:
        idx[s] = {}
        for x in re.findall(r'href="([^"?]+\.png)"', get(base).decode('utf8', 'replace')):
            x = urllib.parse.unquote(html.unescape(x)); idx[s].setdefault(norm(x[:-4]), []).append(x)
    c = sorted(idx[s].get(norm(b), []), key=lambda x: (x[:-4] != b.replace('&', '_'), 'USA' not in x and 'World' not in x, len(x)))
    for x in c[:12]:
        try: d = get(base + urllib.parse.quote(x))
        except OSError: continue
        if d[:4] == b'\x89PNG':  # Android detects the type from the content, even when named .jpg
            open(o, 'wb').write(d); n += 1; break
    else: missing.append(l)
print(n, 'covers ready'); print('No box art (the image next to the game will be used):', missing or 'none')
