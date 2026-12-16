import os,sys,zipfile,hashlib,json,shutil,subprocess
from pathlib import Path
from PIL import Image
D=Path(__file__).parent;P=D/'p'
base=Path(sys.argv[1]);base_commit=sys.argv[2];stage=sys.argv[3];scanner=Path(sys.argv[4])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for n in ('before.png','after.png'):
 p=P/n;b=p.read_bytes();i=8;chunks=[b[:8]];assert b[:8]==b'\x89PNG\r\n\x1a\n'
 while i<len(b):
  k=int.from_bytes(b[i:i+4],'big')+12
  if b[i+4:i+8] in (b'IHDR',b'IDAT',b'IEND'):chunks.append(b[i:i+k])
  i+=k
 assert i==len(b);p.write_bytes(b''.join(chunks));Image.open(p).verify()
native=P/'candidate.blend';scratch=Path(os.environ.get('STAGE_RAW_DIRECTORY',str(D)));a=scratch/'base.raw';b=scratch/'result.raw'
for x,y in [(base,a),(native,b)]:
 with y.open('wb') as f:subprocess.run(['zstd','-dcq',str(x)],stdout=f,check=True)
subprocess.run(['zstd','-q','-3','--long=30','--patch-from='+str(a),str(b),'-o',str(P/'model.patch.zst')],check=True)
base_raw_sha=sha(a);a.unlink()
c=D/'canonical.blend'
subprocess.run([sys.executable,str(D/'frame_tool.py'),'canonical',str(D),str(b),str(c)],check=True)
c.replace(native)
scope={};exec(scanner.read_text().split('zpath=')[0],scope)
with b.open('rb') as f: raw_scan=scope['stream']('native',f)
result_raw_sha=raw_scan['sha256'];b.unlink()
files=['README.md','build.py','preview.py','qa.json','before.png','after.png']
for n in files+['restore.py','frame_tool.py','join.py','pack.py']:
 p=(P/n) if n in files else D/n; scope['chk'](n,p.read_bytes())
for n,extra in [('transport.zip','model.patch.zst'),('standalone.zip','candidate.blend')]:
 with zipfile.ZipFile(D/n,'w') as z:
  for name in sorted(files+[extra]):
   i=zipfile.ZipInfo(name,(2026,12,5,0,0,0));i.compress_type=zipfile.ZIP_STORED;i.external_attr=0o600<<16
   with z.open(i,'w') as dest,(P/name).open('rb') as src:shutil.copyfileobj(src,dest,4*1024*1024)
delta=D/'transport.zip';parts=[];(D/'parts').mkdir(exist_ok=True)
with delta.open('rb') as f:
 while blob:=f.read(275000):
  name=f'parts/delta-{len(parts)+1:03}.bin';(D/name).write_bytes(blob)
  parts.append(dict(path=name,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),git_blob_sha=hashlib.sha1(('blob '+str(len(blob))+'\0').encode()+blob).hexdigest()))
m=dict(stage=stage,status='INCOMPLETE',base_commit=base_commit,base_native_sha256=sha(base),base_raw_sha256=base_raw_sha,native_sha256=sha(native),raw_sha256=result_raw_sha,standalone_sha256=sha(D/'standalone.zip'),transport='canonical_zstd_delta_v1_zip',delta_archive_bytes=delta.stat().st_size,delta_archive_sha256=sha(delta),parts=parts)
(D/'MANIFEST.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
print(json.dumps(m))






