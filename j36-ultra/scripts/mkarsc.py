import struct,sys
def pool(S):
    o=b'';d=b''
    for x in S: o+=struct.pack('<I',len(d)); d+=struct.pack('<H',len(x))+x.encode('utf-16le')+b'\0\0'
    d+=b'\0'*(-len(d)%4); return struct.pack('<HHIIIIII',1,28,28+len(o)+len(d),len(S),0,0,28+len(o),0)+o+d
g=pool(['res/xml/g.xml']); t=pool(['xml']); k=pool(['g'])
spec=struct.pack('<HHIBBHII',0x202,16,20,1,0,0,1,0)
cfg=struct.pack('<I',48)+b'\0'*44; hs=20+48
ty=struct.pack('<HHIBBHII',0x201,hs,hs+4+16,1,0,0,1,hs+4)+cfg+struct.pack('<I',0)+struct.pack('<HHIHBBI',8,0,0,8,0,3,0)
H=288; body=t+k+spec+ty
pk=struct.pack('<HHII',0x200,H,H+len(body),0x7f)+'peque.kid'.encode('utf-16le').ljust(256,b'\0')+struct.pack('<IIIII',H,1,H+len(t),1,0)+body
o=g+pk; open(sys.argv[1],'wb').write(struct.pack('<HHII',2,12,12+len(o),1)+o)
