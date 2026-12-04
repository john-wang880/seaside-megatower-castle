import hashlib,json,pathlib,sys
root=pathlib.Path(__file__).resolve().parent
data=json.loads((root/'MANIFEST.json').read_text())
parts=[(row,(root/row['path']).read_bytes()) for row in data['parts']]
for row,b in parts:
 assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'], row['path']
payload=b''.join(b for _,b in parts)
assert len(payload)==data['delta_archive_bytes']
assert hashlib.sha256(payload).hexdigest()==data['delta_archive_sha256']
with open(sys.argv[1],'xb') as f:f.write(payload)
