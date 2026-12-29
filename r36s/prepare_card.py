#!/usr/bin/env python3
"""Marks the games for kid mode and copies the installer to the card (EASYROMS partition). Never moves or deletes games.
Usage: prepare_card.py CARD games.txt      (one per line: folder/file|Display name)"""
import os, shutil, sys, time, xml.etree.ElementTree as ET
if len(sys.argv) != 3: sys.exit(__doc__)
R, games = sys.argv[1:]; A = os.path.dirname(os.path.abspath(__file__)); S = {}; missing = []
for l in open(games, encoding='utf8'):
    l = l.strip()
    if not l or l.startswith('#'): continue
    p, _, n = l.partition('|'); s, _, f = p.partition('/')
    if not f or not os.path.isfile(os.path.join(R, s, f)): missing.append(l); continue
    S.setdefault(s, {})[f] = n or os.path.splitext(f)[0]
if missing: sys.exit('Games not found (nothing was changed):\n  ' + '\n  '.join(missing))
if not S: sys.exit('The list is empty')
stamp = time.strftime('.%Y%m%d-%H%M%S.bak'); S.setdefault('ports', {})
T = {}
for s in sorted(d for d in os.listdir(R) if os.path.isfile(os.path.join(R, d, 'gamelist.xml')) or d in S):
    g = os.path.join(R, s, 'gamelist.xml'); T[s] = ET.parse(g).getroot() if os.path.exists(g) else ET.Element('gameList')
def put(g, t, v):
    e = g.find(t)
    if e is None: e = ET.SubElement(g, t)
    e.text = v
for s, root in T.items():
    q = dict(S.get(s, {}))
    for g in root.findall('game'):
        f = (g.findtext('path') or '').replace('./', '', 1)
        if f in q: put(g, 'name', q.pop(f)); put(g, 'favorite', 'true'); put(g, 'kidgame', 'true')
        else:
            for t in ('favorite', 'kidgame'):
                for e in g.findall(t): g.remove(e)
    for f, n in q.items():
        g = ET.SubElement(root, 'game'); put(g, 'path', './' + f); put(g, 'name', n); put(g, 'favorite', 'true'); put(g, 'kidgame', 'true')
    if s == 'ports' and not any(g.findtext('path') == './SetupConsole.sh' for g in root):
        g = ET.Element('game'); root.insert(0, g)
        for t, v in (('path', './SetupConsole.sh'), ('name', '000 PRESS A TO SET UP KID MODE'), ('favorite', 'true'), ('kidgame', 'true')): put(g, t, v)
    p = os.path.join(R, s, 'gamelist.xml')
    if os.path.exists(p): shutil.copyfile(p, p + stamp)
    ET.ElementTree(root).write(p, encoding='utf-8', xml_declaration=True)
P = os.path.join(R, '_kidmode'); shutil.copytree(os.path.join(A, 'theme'), os.path.join(P, 'theme'), dirs_exist_ok=True)
shutil.copyfile(os.path.join(A, 'kidmode.py'), os.path.join(P, 'kidmode.py')); shutil.copyfile(os.path.join(A, 'Restore normal mode.sh'), os.path.join(P, 'Restore normal mode.sh'))
shutil.copyfile(os.path.join(A, 'SetupConsole.sh'), os.path.join(R, 'ports', 'SetupConsole.sh'))
print(sum(map(len, S.values())), 'games marked. Copies of the previous lists: *' + stamp)
