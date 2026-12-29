import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from miniadb import Adb
a=Adb(sys.argv[1]); i,b=a.open('exec:screencap -p'); o=b''
while True:
    c,x,y,d=a.rx()
    if y!=i: continue
    if c==b'WRTE': o+=d; a.tx(b'OKAY',i,b)
    elif c==b'CLSE': break
open(sys.argv[2],'wb').write(o); print(len(o),o[:4])
