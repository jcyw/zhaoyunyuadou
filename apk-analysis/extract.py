import zipfile,struct,os
Z=zipfile.ZipFile('com.mihuan.zyyad.mi_pjb.apk')
def raw(h): return Z.read('assets/cache/dcc2.0/objects/'+h[:2]+'/'+h[2:])
def unwrap(b):
 if b[:8]!=b'layadcc2': return b,None
 _,key,size=struct.unpack('<I8sI',b[8:24]); d=bytearray(b[24:])
 if any(key): d=bytearray(x^key[i%8] for i,x in enumerate(d))
 assert len(d)==size,(len(d),size)
 return bytes(d),key
def parse_tree(b):
 assert b.startswith(b'tree '),b[:20]
 nul=b.index(0,5); declared=int(b[5:nul]); off=(nul+4)&~3; end=off+declared; out=[]
 while off<end and any(b[off:]):
  sp=b.index(32,off); nul=b.index(0,sp)
  mode=b[off:sp].decode('ascii').lstrip('\x00'); path=b[sp+1:nul].decode(); oid=b[nul+1:nul+21].hex()
  off=nul+21
  while off<len(b) and b[off]==0: off+=1
  out.append((mode,path,oid))
 return out
root='2c4571d67d5d1e534bbe29157607fcd414e83582'; files=[]
def walk(h,p=''):
 b,_=unwrap(raw(h))
 if b.startswith(b'tree '):
  for mode,n,ch in parse_tree(b):
   if mode.startswith('4'): walk(ch,p+n+'/')
   else: files.append((p+n,ch,len(unwrap(raw(ch))[0])))
 else: files.append((p,h,len(b)))
walk(root)
os.makedirs('apk-analysis/decoded',exist_ok=True)
for p,h,n in files:
 b,_=unwrap(raw(h)); out='apk-analysis/decoded/'+p; os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(b)
open('apk-analysis/filemap.txt','w',encoding='utf8').write('\n'.join(f'{p}\t{h}\t{n}' for p,h,n in files))
print('files',len(files)); print('\n'.join(f'{p}\t{n}' for p,h,n in files[:40]))
