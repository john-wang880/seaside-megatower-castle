import pathlib,json,hashlib,subprocess as s,sys
d=pathlib.Path(sys.argv[1]); helper=pathlib.Path(sys.argv[2]); src=pathlib.Path(sys.argv[3]); m=json.loads((d/'QUICK_RESTORE.json').read_text())
def sha(f):
 with f.open('rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
assert sha(src)==m['source_native_sha256']
a,b,z,c=(d/n for n in ('source.raw','result.raw','joined.zst','candidate.blend'))
with a.open('wb') as f:s.run(['zstd','-dcq',str(src)],stdout=f,check=True)
assert sha(a)==m['source_raw_sha256']
with z.open('wb') as f:
 for e in m['parts']:
  v=(d/e['path']).read_bytes();assert len(v)==e['bytes'] and hashlib.sha256(v).hexdigest()==e['sha256'];f.write(v)
assert sha(z)==m['patch_sha256']
s.run(['zstd','-dq','--long=30','--patch-from='+str(a),str(z),'-o',str(b)],check=True)
assert sha(b)==m['target_raw_sha256']
s.run(['python',str(helper/'frame_tool.py'),'canonical',str(helper),str(b),str(c)],check=True)
assert sha(c)==m['target_native_sha256']
for v in (a,b,z):v.unlink()
print('Exact shortcut reconstruction:',sha(c))

