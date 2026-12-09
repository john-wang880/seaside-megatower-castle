import subprocess,hashlib,json,sys,tempfile
from pathlib import Path
D=Path(__file__).parent
s=Path(sys.argv[1]); n=D/'p/candidate.blend'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with tempfile.TemporaryDirectory(dir=D) as d:
 d=Path(d); a=d/'from.raw';b=d/'target.raw';p=d/'patch'
 for x,y in [(s,a),(n,b)]:
  with y.open('wb') as f:subprocess.run(['zstd','-dcq',str(x)],stdout=f,check=True)
 sm=sha(a);tm=sha(b)
 m=dict(version=1,source_stage='S200',source_native_sha256=sha(s),source_raw_sha256=sm,target_stage='S258',target_native_sha256=sha(n),target_raw_sha256=tm)
 assert m['source_native_sha256']=='a924c1915657b97b3c8af102d4af7cf0b602abe9e2161a313a5bb9cf9d1fd9ad'
 assert m['target_raw_sha256']==json.loads((D/'MANIFEST.json').read_text())['raw_sha256']
 subprocess.run(['zstd','-q','-3','--long=30','--patch-from='+str(a),str(b),'-o',str(p)],check=True)
 m.update(patch_bytes=p.stat().st_size,patch_sha256=sha(p),parts=[])
 (D/'quick_parts').mkdir(exist_ok=True)
 with p.open('rb') as f:
  while bb:=f.read(275000):
   name=f'quick_parts/rollup-{len(m["parts"])+1:03}.bin';(D/name).write_bytes(bb)
   m['parts'].append(dict(path=name,bytes=len(bb),sha256=hashlib.sha256(bb).hexdigest(),git_blob_sha=hashlib.sha1(('blob '+str(len(bb))+'\0').encode()+bb).hexdigest()))
(D/'QUICK_RESTORE.json').write_text(json.dumps(m,indent=2)+'\n')
print('parts=',len(m['parts']))

