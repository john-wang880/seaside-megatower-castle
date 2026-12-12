import bpy,bmesh,sys,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();q=json.loads(Path(sys.argv[-1]).read_text());P='S327 | '
old=sorted(o.name for o in s.objects if not o.name.startswith(P))
assert len(old)==q['old_count'] and hashlib.sha256('\n'.join(old).encode()).hexdigest()==q['old_hash']
new=[o for o in s.objects if o.name.startswith(P)]
assert len(new)==q['new_count'] and len(new)>55
t=bpy.data.objects[q['terrain']];T=BVHTree.FromObject(t,d);I=t.matrix_world.inverted()
def ground(x,y):
 p,*_=T.ray_cast(I@Vector((x,y,70)),I.to_3x3()@Vector((0,0,-1)))
 assert p is not None
 return (t.matrix_world@p).z
for o in new:
 b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0;b.free()
 ds=[v.co.z-ground(v.co.x,v.co.y) for v in o.data.vertices]
 assert min(ds)<-.045 and max(ds)>.007,(o.name,min(ds),max(ds))
for x,y,n,z in q['protected']:
 ok,p,nn,i,o,m=s.ray_cast(d,(x,y,16),(0,0,-1))
 assert ok and n==o.name and abs(p.z-z)<1.5e-5
sections=[]
for x,y,z in q['section']:
 ok,p,n,i,o,m=s.ray_cast(d,(x,y,z+1),(0,0,-1))
 assert ok and o.name.startswith(P),(x,y,z,o and o.name,p)
 sections.append(p.z)
print('COLD VERIFIED',len(old),len(new),len(q['protected']),len(sections),round(sections[0]-sections[-1],3))
