import hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
data=json.loads((root/'MANIFEST.json').read_text())
out=Path(sys.argv[1]);h=hashlib.sha256();n=0
with out.open('xb') as f:
 for p in data['parts']:
  b=(root/p['path']).read_bytes()
  assert len(b)==p['bytes'] and hashlib.sha256(b).hexdigest()==p['sha256'],p['path']
  f.write(b);h.update(b);n+=len(b)
assert n==data['delta_archive_bytes'] and h.hexdigest()==data['delta_archive_sha256']
















