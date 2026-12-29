import sys,struct,time; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from miniadb import Adb
a=Adb(sys.argv[1]); d=open(sys.argv[2],'rb').read(); r=sys.argv[3]
l,b=a.open('sync:')
def w(x):
    for i in range(0,len(x),4096):
        a.tx(b'WRTE',l,b,x[i:i+4096])
        while True:
            c,p,q,z=a.rx()
            if c==b'OKAY' and q==l: break
n=(r+',33188').encode(); m=b'SEND'+struct.pack('<I',len(n))+n
for i in range(0,len(d),65536): x=d[i:i+65536]; m+=b'DATA'+struct.pack('<I',len(x))+x
w(m+b'DONE'+struct.pack('<I',int(time.time())))
while True:
    c,p,q,z=a.rx()
    if c==b'WRTE': print(z[:4],len(d)); a.tx(b'OKAY',l,b); break
