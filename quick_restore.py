"""Optional verified S200-to-S246 short restoration path. Ordered stage history is unchanged."""
from pathlib import Path
import json,hashlib,subprocess,sys,tempfile
parent=Path(__file__).resolve().parent
m=json.loads((parent/'QUICK_RESTORE.json').read_text())
base,output=map(Path,sys.argv[1:])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)==m['source_native_sha256']
output.parent.mkdir(parents=True,exist_ok=True);assert not output.exists()
with tempfile.TemporaryDirectory(dir=output.parent) as t:
 t=Path(t);a=t/'base.raw';b=t/'result.raw';p=t/'patch.zst';e=t/'candidate.blend'
 with p.open('wb') as f:
  for part in m['parts']:
   data=(parent/part['path']).read_bytes()
   assert len(data)==part['bytes'] and hashlib.sha256(data).hexdigest()==part['sha256']
   f.write(data)
 assert p.stat().st_size==m['patch_bytes'] and sha(p)==m['patch_sha256']
 with a.open('wb') as f:subprocess.run(['zstd','-dcq',str(base)],stdout=f,check=True)
 assert sha(a)==m['source_raw_sha256']
 subprocess.run(['zstd','-dq','--long=30','--patch-from='+str(a),str(p),'-o',str(b)],check=True)
 assert sha(b)==m['target_raw_sha256']
 subprocess.run([sys.executable,str(parent/'frame_tool.py'),'canonical',str(parent),str(b),str(e)],check=True)
 assert sha(e)==m['target_native_sha256'];e.rename(output)
print('QUICK_RESTORE_VERIFIED',m['source_stage'],m['target_stage'],sha(output))
