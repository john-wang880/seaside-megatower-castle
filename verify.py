import bpy,bmesh,sys,json,hashlib
from pathlib import Path
q=json.loads(Path(sys.argv[-1]).read_text());s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();P='S328 | '
old=sorted(o.name for o in s.objects if not o.name.startswith(P))
assert len(old)==q['old_count'] and hashlib.sha256('\n'.join(old).encode()).hexdigest()==q['old_hash']
new=[o for o in s.objects if o.name.startswith(P)];assert q['new_count']==len(new)==14,(q['new_count'],len(new))
assert min(v.co.y for o in new for v in o.data.vertices)>=42.218
assert max(v.co.y for o in new for v in o.data.vertices)<42.915
for o in new:
 b=bmesh.new();b.from_mesh(o.data)
 assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0
 b.free()
for points,zstart,dist in ((q['routes'],29.056,.12),(q['basin'],30.28,.55)):
 for x,y,n,z in points:
  hit,p,nn,i,o,m=s.ray_cast(d,(x,y,zstart),(0,0,-1),distance=dist)
  assert hit and n==o.name and abs(p.z-z)<2e-5,(x,y,n,o and o.name)
x,y,z=q['spout']
for dx in (-.011,0,.011):
 for dy in (-.011,0,.011):
  hit,p,nn,i,o,m=s.ray_cast(d,(x+dx,y+dy,z),(0,0,-1),distance=1.0)
  assert hit and 'wash bottom liner' in o.name and .79<z-p.z<.91,(o and o.name,p)
for x in (29.64,30.35):
 for z in (30.50,30.54,30.57,30.60):
  hit,p,nn,i,o,m=s.ray_cast(d,(x,42.86,z),(0,-1,0),distance=.67)
  assert hit and 'Cleft stone support corbel' in o.name,(x,z,o and o.name)
print('COLD VERIFIED',len(old),len(new),len(q['routes']),len(q['basin']),9,8)
