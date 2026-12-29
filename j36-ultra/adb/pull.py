import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from miniadb import Adb
a=Adb(sys.argv[1])
for r,l in zip(sys.argv[2::2],sys.argv[3::2]):
    i,b=a.open('exec:cat '+r); o=open(l,'wb')
    while True:
        c,x,y,d=a.rx()
        if y!=i: continue
        if c==b'WRTE': o.write(d); a.tx(b'OKAY',i,b)
        elif c==b'CLSE': a.tx(b'CLSE',i,b); break
    o.close(); print(l,open(l,'rb').seek(0,2))
