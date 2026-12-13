"""Record exceptional frames and reconstruct a Blender zstd seekable wrapper."""
import ctypes as C,ctypes.util,sys,struct,hashlib,json
from pathlib import Path
H=lambda a:hashlib.sha256(a).hexdigest()
Z=C.CDLL(ctypes.util.find_library('zstd'))
def sig(n,args,out):
 f=getattr(Z,n);f.argtypes=args;f.restype=out;return f
P=C.c_void_p;S=C.c_size_t; I=C.c_int
create=sig('ZSTD_createCCtx',[],P)
setp=sig('ZSTD_CCtx_setParameter',[P,I,I],S)
compress=sig('ZSTD_compress2',[P,P,S,P,S],S)
bound=sig('ZSTD_compressBound',[S],S)
err=sig('ZSTD_isError',[S],C.c_uint)
ctx=create(); assert ctx
for p,v in [(100,3),(201,1)]:assert not err(setp(ctx,p,v))
def encode(raw):
 dst=C.create_string_buffer(bound(len(raw)))
 n=compress(ctx,dst,len(dst),raw,len(raw));assert not err(n)
 return dst.raw[:n]
dir=Path(sys.argv[2])
if sys.argv[1]=='record':
 npath,rpath=map(Path,sys.argv[3:])
 b=npath.read_bytes()
 n,flags,magic=struct.unpack_from('<IBI',b,len(b)-9)
 assert n>0 and flags==0 and magic==0x8f92eab1
 t=len(b)-9-8*n-8
 assert struct.unpack_from('<II',b,t)==(0x184d2a5e,8*n+9)
 entries=[];offset=0
 with rpath.open('rb') as f:
  for i in range(n):
   p,l=struct.unpack_from('<II',b,t+8+i*8)
   old=b[offset:offset+p]; assert old[:4]==bytes.fromhex('28b52ffd')
   raw=f.read(l);assert len(raw)==l
   special=encode(raw)!=old
   if special:(dir/f'frame-{i}.zst').write_bytes(old)
   entries.append([p,l,H(old),special]);offset+=p
  assert offset==t and not f.read(1)
 d={'frames':entries,'native_sha256':H(b)}
 (dir/'frames.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
 print('frames',n,'exception',sum(x[3] for x in entries))
elif sys.argv[1]=='restore':
 raw,dst=map(Path,sys.argv[3:])
 d=json.loads((dir/'frames.json').read_text()); entries=d['frames'];h=hashlib.sha256()
 with raw.open('rb') as f,dst.open('xb') as o:
  for i,(p,l,hs,special) in enumerate(entries):
   s=f.read(l);assert len(s)==l
   b=(dir/f'frame-{i}.zst').read_bytes() if special else encode(s)
   assert len(b)==p and H(b)==hs,(i,p,l,special)
   if special:
    import subprocess
    assert subprocess.check_output(['zstd','-dcq'],input=b)==s
   o.write(b);h.update(b)
  assert not f.read(1)
  tail=struct.pack('<II',0x184d2a5e,8*len(entries)+9)+b''.join(struct.pack('<II',p,l) for p,l,_,_ in entries)+struct.pack('<IBI',len(entries),0,0x8f92eab1)
  o.write(tail);h.update(tail)
 assert h.hexdigest()==d['native_sha256']
elif sys.argv[1]=='canonical':
 raw,dst=map(Path,sys.argv[3:])
 version=sig('ZSTD_versionString',[],C.c_char_p)().decode()
 print('canonical encoder libzstd',version)
 # Constant raw chunk size; one independent checksummed frame per chunk.
 entries=[]
 with raw.open('rb') as f,dst.open('xb') as o:
  while data:=f.read(1536*1024):
   frame=encode(data); entries.append((len(frame),len(data)));o.write(frame)
  o.write(struct.pack('<II',0x184d2a5e,8*len(entries)+9)+b''.join(struct.pack('<II',p,l) for p,l in entries)+struct.pack('<IBI',len(entries),0,0x8f92eab1))
else:raise SystemExit('record, restore or canonical')
















