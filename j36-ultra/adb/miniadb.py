# Minimal adb client over Wi-Fi, for when the official adb is not available. Usage: miniadb.py IP "command"...
import socket,struct,sys,os,subprocess,base64
D=os.path.dirname(os.path.abspath(__file__)); K=D+'/key.pem'
def key():
    if not os.path.exists(K): subprocess.run(['openssl','genrsa','-out',K,'2048'],check=True,stderr=subprocess.DEVNULL); os.chmod(K,0o600)
    m=subprocess.run(['openssl','rsa','-in',K,'-noout','-modulus'],check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL).stdout.decode()
    return int(m.split('=')[1],16)
def pub():
    n=key(); r=1<<32; w=lambda v:b''.join(struct.pack('<I',(v>>(32*i))&0xffffffff) for i in range(64))
    return base64.b64encode(struct.pack('<II',64,(-pow(n,-1,r))%r if sys.version_info>=(3,8) else 0)+w(n)+w(pow(1<<2048,2,n))+struct.pack('<I',65537))+b' mac@local\0'
def sign(t): 
    p=bytes.fromhex('3021300906052b0e03021a05000414')+t
    return subprocess.run(['openssl','rsautl','-sign','-inkey',K,'-pkcs'],input=p,check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL).stdout
class Adb:
    def __init__(s,h,t=60):
        s.s=socket.create_connection((h,5555),10); s.s.settimeout(t); s.id=0; key()
        s.tx(b'CNXN',0x01000000,4096,b'host::\0'); st=0
        while True:
            c,a,b,d=s.rx()
            if c==b'CNXN': s.banner=d.decode(errors='replace'); s.mx=min(b,4096); return
            if c==b'AUTH':
                if st==0: s.tx(b'AUTH',2,0,sign(d)); st=1
                elif st==1: print('WAITING: accept the prompt on the console',flush=True); s.tx(b'AUTH',3,0,pub()); st=2
    def tx(s,c,a,b,d=b''): s.s.sendall(struct.pack('<4sIIIII',c,a,b,len(d),sum(d)&0xffffffff,struct.unpack('<I',c)[0]^0xffffffff)+d)
    def rd(s,n):
        b=b''
        while len(b)<n:
            x=s.s.recv(n-len(b))
            if not x: raise EOFError('connection closed')
            b+=x
        return b
    def rx(s):
        c,a,b,n,_,_=struct.unpack('<4sIIIII',s.rd(24)); return c,a,b,s.rd(n)
    def open(s,svc):
        s.id+=1; s.tx(b'OPEN',s.id,0,svc.encode()+b'\0')
        while True:
            c,a,b,d=s.rx()
            if b!=s.id: continue
            if c==b'OKAY': return s.id,a
            if c==b'CLSE': raise IOError('refused '+svc)
    def sh(s,cmd,raw=False):
        l,r=s.open('shell:'+cmd); o=b''
        while True:
            c,a,b,d=s.rx()
            if b!=l: continue
            if c==b'WRTE': o+=d; s.tx(b'OKAY',l,r)
            elif c==b'CLSE': s.tx(b'CLSE',l,r); break
        return o if raw else o.decode('utf8','replace').replace('\r\n','\n')
if __name__=='__main__':
    a=Adb(sys.argv[1]); print(a.banner)
    for c in sys.argv[2:]: print('$',c); print(a.sh(c))
