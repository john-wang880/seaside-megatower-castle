import bpy,bmesh,hashlib,json,sys
from pathlib import Path
q=json.loads(Path(sys.argv[-1]).read_text());s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
old=sorted(o.name for o in s.objects if not o.name.startswith('S326 | '))
assert len(old)==q['old_count'] and hashlib.sha256('\n'.join(old).encode()).hexdigest()==q['old_hash']
new=[o for o in s.objects if o.name.startswith('S326 | ')];assert len(new)==q['new_count']==65,len(new)
assert max(v.co.y for o in new for v in o.data.vertices)<=54.400
for o in new:
 b=bmesh.new();b.from_mesh(o.data);assert b.calc_volume(signed=True)>0 and all(e.is_manifold for e in b.edges);b.free()
for x,y,n,z in q['route']:
 hit,p,no,ii,o,m=s.ray_cast(d,(x,y,29.07),(0,0,-1),distance=.1)
 assert hit and o.name==n and abs(p.z-z)<2e-5
for group in range(3):
 for i in range(12):
  x=(14.39,15.81,17.39)[group]+i*.118
  for y in (54.09,54.145,54.25,54.35):
   hit,p,no,ii,o,m=s.ray_cast(d,(x,y,29.58),(0,0,-1),distance=.18)
   assert hit and 'Oak wall perch' in o.name and abs(p.z-29.5)<.002,(group,i,x,y,o and o.name,p)
for i in range(58):
 x=14.43+.073*i
 hit,p,no,ii,o,m=s.ray_cast(d,(x,54.182,30.18),(0,0,-1),distance=.2)
 assert hit and 'Continuous rounded oak handhold' in o.name and 30.099<p.z<30.112,(x,o and o.name,p)
print('COLD VERIFIED',len(old),len(new),len(q['route']),144,58)
