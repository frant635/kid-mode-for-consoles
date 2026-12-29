#!/usr/bin/env python3
"""Marca los juegos del modo nino y copia el instalador a la tarjeta (particion EASYROMS). No mueve ni borra juegos.
Uso: preparar_tarjeta.py TARJETA juegos.txt      (cada linea: carpeta/archivo|Nombre visible)"""
import os, shutil, sys, time, xml.etree.ElementTree as ET
if len(sys.argv) != 3: sys.exit(__doc__)
R, lista = sys.argv[1:]; A = os.path.dirname(os.path.abspath(__file__)); S = {}; mal = []
for l in open(lista, encoding='utf8'):
    l = l.strip()
    if not l or l.startswith('#'): continue
    p, _, n = l.partition('|'); s, _, f = p.partition('/')
    if not f or not os.path.isfile(os.path.join(R, s, f)): mal.append(l); continue
    S.setdefault(s, {})[f] = n or os.path.splitext(f)[0]
if mal: sys.exit('No encuentro estos juegos (no he cambiado nada):\n  ' + '\n  '.join(mal))
if not S: sys.exit('La lista esta vacia')
marca = time.strftime('.%Y%m%d-%H%M%S.copia'); S.setdefault('ports', {})
T = {}
for s in sorted(d for d in os.listdir(R) if os.path.isfile(os.path.join(R, d, 'gamelist.xml')) or d in S):
    g = os.path.join(R, s, 'gamelist.xml'); T[s] = ET.parse(g).getroot() if os.path.exists(g) else ET.Element('gameList')
def pon(g, t, v):
    e = g.find(t)
    if e is None: e = ET.SubElement(g, t)
    e.text = v
for s, root in T.items():
    q = dict(S.get(s, {}))
    for g in root.findall('game'):
        f = (g.findtext('path') or '').replace('./', '', 1)
        if f in q: pon(g, 'name', q.pop(f)); pon(g, 'favorite', 'true'); pon(g, 'kidgame', 'true')
        else:
            for t in ('favorite', 'kidgame'):
                for e in g.findall(t): g.remove(e)
    for f, n in q.items():
        g = ET.SubElement(root, 'game'); pon(g, 'path', './' + f); pon(g, 'name', n); pon(g, 'favorite', 'true'); pon(g, 'kidgame', 'true')
    if s == 'ports' and not any(g.findtext('path') == './PrepararConsola.sh' for g in root):
        g = ET.Element('game'); root.insert(0, g)
        for t, v in (('path', './PrepararConsola.sh'), ('name', '000 PULSA A PARA PREPARAR LA CONSOLA'), ('favorite', 'true'), ('kidgame', 'true')): pon(g, t, v)
    p = os.path.join(R, s, 'gamelist.xml')
    if os.path.exists(p): shutil.copyfile(p, p + marca)
    ET.ElementTree(root).write(p, encoding='utf-8', xml_declaration=True)
P = os.path.join(R, '_peque'); shutil.copytree(os.path.join(A, 'tema'), os.path.join(P, 'tema'), dirs_exist_ok=True)
shutil.copyfile(os.path.join(A, 'peque.py'), os.path.join(P, 'peque.py')); shutil.copyfile(os.path.join(A, 'Restaurar modo normal.sh'), os.path.join(P, 'Restaurar modo normal.sh'))
shutil.copyfile(os.path.join(A, 'PrepararConsola.sh'), os.path.join(R, 'ports', 'PrepararConsola.sh'))
print(sum(map(len, S.values())), 'juegos marcados. Copias de las listas: *' + marca)
