import struct,sys,subprocess,re
import xml.etree.ElementTree as ET
JAR=sys.argv[3]; N='http://schemas.android.com/apk/res/android'
def R(c):
    o=subprocess.run(['javap','-constants','-cp',JAR,'android.R$'+c],stdout=subprocess.PIPE).stdout.decode()
    return {a:int(b) for a,b in re.findall(r'int (\w+) = (-?\d+);',o)}
at,st=R('attr'),R('style'); root=ET.parse(sys.argv[1]).getroot()
names=sorted({k.split('}')[1] for e in root.iter() for k in e.attrib if k.startswith('{')},key=lambda n:at[n]); S=list(names)
def s(x):
    if x not in S[len(names):]: S.append(x)
    return S.index(x,len(names))
FL={'configChanges':{'keyboard':16,'keyboardHidden':32,'navigation':64,'orientation':128,'screenSize':1024},'launchMode':{'singleTask':2},'screenOrientation':{'landscape':0}}
body=b''; NO=0xffffffff
def node(t,b): return struct.pack('<HHIII',t,16,16+len(b),1,NO)+b
P,U=s('android'),s(N); body+=node(0x100,struct.pack('<II',P,U))
def el(e):
    global body
    A=[]
    for k,v in e.attrib.items():
        if k.startswith('{'):
            n=k.split('}')[1]; i=names.index(n); u=U
            if n in FL: d=sum(FL[n][x] for x in v.split('|')) if n=='configChanges' else FL[n][v]; T=(NO,17 if n=='configChanges' else 16,d)
            elif v in('true','false'): T=(NO,18,NO if v=='true' else 0)
            elif v.startswith('@android:style/'): T=(NO,1,st[v.split('/')[1].replace('.','_')])
            elif v.startswith('@0x'): T=(NO,1,int(v[1:],16))
            elif v.isdigit() and n!='versionName': T=(NO,16,int(v))
            else: T=(s(v),3,s(v))
        else: u,i,T=NO,s(k),(s(v),3,s(v))
        A.append((at.get(names[i],0) if u==U else NO,struct.pack('<IIIHBBI',u,i,T[0],8,0,T[1],T[2])))
    A=[a for _,a in sorted(A,key=lambda z:z[0])]
    body+=node(0x102,struct.pack('<IIHHHHHH',NO,s(e.tag),20,20,len(A),0,0,0)+b''.join(A))
    for c in e: el(c)
    body+=node(0x103,struct.pack('<II',NO,s(e.tag)))
el(root); body+=node(0x101,struct.pack('<II',P,U))
off=b'';dat=b''
for x in S: off+=struct.pack('<I',len(dat)); dat+=struct.pack('<H',len(x))+x.encode('utf-16le')+b'\0\0'
dat+=b'\0'*(-len(dat)%4); pool=struct.pack('<HHIIIIII',1,28,28+len(off)+len(dat),len(S),0,0,28+len(off),0)+off+dat
rm=struct.pack('<HHI',0x180,8,8+4*len(names))+b''.join(struct.pack('<I',at[n]) for n in names)
o=pool+rm+body; open(sys.argv[2],'wb').write(struct.pack('<HHI',3,8,8+len(o))+o)
