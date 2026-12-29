import sys,struct,time,glob,os; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from miniadb import Adb
a=Adb(sys.argv[1]); l,b=a.open('sync:'); ok=0; bad=[]
def w(x):
    acks=0
    for i in range(0,len(x),4096):
        a.tx(b'WRTE',l,b,x[i:i+4096])
        while True:
            c,p,q,z=a.rx()
            if c==b'OKAY' and q==l: break
for f in sorted(glob.glob(sys.argv[2]+'/*.jpg')):
    d=open(f,'rb').read(); n=(sys.argv[3]+'/'+os.path.basename(f)+',33188').encode()
    w(b'SEND'+struct.pack('<I',len(n))+n+b'DATA'+struct.pack('<I',len(d))+d+b'DONE'+struct.pack('<I',int(time.time())))
    while True:
        c,p,q,z=a.rx()
        if c==b'WRTE':
            a.tx(b'OKAY',l,b)
            if z[:4]==b'OKAY': ok+=1
            else: bad.append((f,z))
            break
print('copied',ok,'failed',bad[:3])
