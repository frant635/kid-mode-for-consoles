#!/usr/bin/env python3
"""Crea la lista de juegos que muestra el modo kid. No mueve ni borra ningun juego.
Uso: lista.py TARJETA juegos.txt      (cada linea: sistema/archivo, p. ej. snes/Mi juego.sfc)"""
import os, shutil, sys, time
if len(sys.argv) != 3: sys.exit(__doc__)
t, lista = sys.argv[1:]; sis = {'nes','snes','gb','gbc','gba','md','gg','ps1','arcade'}; out = ''; ult = None; n = 0; mal = []
for l in open(lista, encoding='utf8'):
    l = l.strip()
    if not l or l.startswith('#'): continue
    s, _, f = l.partition('/')
    if s not in sis or not f or not os.path.isfile(os.path.join(t, 'games', s, f)): mal.append(l); continue
    if s != ult: out += '[%s]\n' % s.upper(); ult = s
    out += '/games/%s/%s\n' % (s, f); n += 1
if mal: sys.exit('No encuentro estos juegos (no he cambiado nada):\n  ' + '\n  '.join(mal))
if not n: sys.exit('La lista esta vacia')
d = os.path.join(t, 'games', 'recommend'); os.makedirs(d, exist_ok=True); r = os.path.join(d, 'recommend.txt')
if os.path.exists(r): shutil.copyfile(r, r + time.strftime('.%Y%m%d-%H%M%S.copia'))
with open(r, 'w', encoding='utf8') as h: h.write(out)
print(n, 'juegos en', r)
