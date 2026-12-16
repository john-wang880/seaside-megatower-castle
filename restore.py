import hashlib,json,subprocess,sys,tempfile,zipfile,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
m=json.loads((root/'MANIFEST.json').read_text())
base,out=(Path(p).resolve() for p in sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
assert not (out/'candidate.blend').exists()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)==m['base_native_sha256']
with tempfile.TemporaryDirectory(dir=out) as d:
 d=Path(d);p=d/'transport.zip';a=d/'base.raw';b=d/'result.raw';c=d/'result.blend'
 subprocess.run([sys.executable,str(root/'join.py'),str(p)],check=True)
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  assert sorted(z.namelist())==sorted(['model.patch.zst','README.md','build.py','preview.py','qa.json','before.png','after.png'])
  z.extractall(d)
 with a.open('wb') as f:subprocess.run(['zstd','-dcq',str(base)],stdout=f,check=True)
 assert sha(a)==m['base_raw_sha256']
 subprocess.run(['zstd','-dq','--long=30','--patch-from='+str(a),str(d/'model.patch.zst'),'-o',str(b)],check=True)
 a.unlink() # base has been authenticated and the patch applied
 assert sha(b)==m['raw_sha256']
 subprocess.run([sys.executable,str(root/'frame_tool.py'),'canonical',str(root),str(b),str(c)],check=True)
 assert sha(c)==m['native_sha256']
 b.unlink() # release temporary raw buffers before writing the standalone archive
 c.replace(out/'candidate.blend')
 with zipfile.ZipFile(out/'standalone.zip','w') as q:
  names=sorted(['candidate.blend','README.md','build.py','preview.py','qa.json','before.png','after.png'])
  for name in names:
   i=zipfile.ZipInfo(name,(2026,12,5,0,0,0));i.compress_type=zipfile.ZIP_STORED;i.external_attr=0o600<<16
   with q.open(i,'w') as dest,((out if name=='candidate.blend' else d)/name).open('rb') as src:
    shutil.copyfileobj(src,dest,4*1024*1024)
 assert sha(out/'standalone.zip')==m['standalone_sha256']
print('VERIFIED',sha(out/'candidate.blend'),sha(out/'standalone.zip'))



















