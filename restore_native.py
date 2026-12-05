import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
m=json.loads((root/'MANIFEST.json').read_text())
base,out=(Path(p).resolve() for p in sys.argv[1:])
assert base.is_file() and not out.exists()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)==m['base_native_sha256']
with tempfile.TemporaryDirectory(dir=out.parent) as d:
 d=Path(d);p=d/'patch.zst';a=d/'base.raw';b=d/'result.raw';c=d/'result.blend'
 subprocess.run([sys.executable,str(root/'join.py'),str(p)],check=True)
 with a.open('wb') as f:subprocess.run(['zstd','-dcq',str(base)],stdout=f,check=True)
 assert sha(a)==m['base_raw_sha256']
 subprocess.run(['zstd','-dq','--long=29','--patch-from='+str(a),str(p),'-o',str(b)],check=True)
 assert sha(b)==m['raw_sha256']
 subprocess.run([sys.executable,str(root/'frame_tool.py'),'canonical',str(root),str(b),str(c)],check=True)
 assert sha(c)==m['native_sha256']
 c.replace(out)
print('VERIFIED',sha(out))

