#!/usr/bin/env python3
"""Creates the list of games shown in kid mode. Never moves or deletes games.
Usage: make_list.py CARD games.txt      (one per line: system/file, e.g. snes/My game.sfc)"""
import os, shutil, sys, time
if len(sys.argv) != 3: sys.exit(__doc__)
t, games = sys.argv[1:]; systems = {'nes','snes','gb','gbc','gba','md','gg','ps1','arcade'}; out = ''; last = None; n = 0; missing = []
for l in open(games, encoding='utf8'):
    l = l.strip()
    if not l or l.startswith('#'): continue
    s, _, f = l.partition('/')
    if s not in systems or not f or not os.path.isfile(os.path.join(t, 'games', s, f)): missing.append(l); continue
    if s != last: out += '[%s]\n' % s.upper(); last = s
    out += '/games/%s/%s\n' % (s, f); n += 1
if missing: sys.exit('Games not found (nothing was changed):\n  ' + '\n  '.join(missing))
if not n: sys.exit('The list is empty')
d = os.path.join(t, 'games', 'recommend'); os.makedirs(d, exist_ok=True); r = os.path.join(d, 'recommend.txt')
if os.path.exists(r): shutil.copyfile(r, r + time.strftime('.%Y%m%d-%H%M%S.bak'))
with open(r, 'w', encoding='utf8') as h: h.write(out)
print(n, 'games in', r)
