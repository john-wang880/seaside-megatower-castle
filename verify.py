import bpy,bmesh,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
path=Path(sys.argv[-1]);q=json.loads(path.read_text());s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
old=sorted(o.name for o in s.objects if not o.name.startswith('S324 | '))
assert len(old)==q['old_count'] and hashlib.sha256('\n'.join(old).encode()).hexdigest()==q['old_names_sha256']
new=[o for o in s.objects if o.name.startswith('S324 | ')]
assert len(new)==q['added']==131
terrain=bpy.data.objects[q['terrain']];tree=BVHTree.FromObject(terrain,dg);i=terrain.matrix_world.inverted()
def ground(x,y):
 p,*_=tree.ray_cast(i@Vector((x,y,35)),i.to_3x3()@Vector((0,0,-1)))
 assert p is not None
 return (terrain.matrix_world@p).z
for o in new:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 clearance=[v.co.z-ground(v.co.x,v.co.y) for v in o.data.vertices]
 assert min(clearance)<-.014 and max(clearance)>.02
 bm.free()
for x,y,z,n in q['protected_route']:
 ok,p,no,idx,o,m=s.ray_cast(dg,(x,y,10),(0,0,-1))
 assert (not ok and n is None) or (ok and o.name==n and abs(z-p.z)<2.e-5)
found=0
for x,y,z in q['contact_probes']:
 ok,p,no,idx,o,m=s.ray_cast(dg,(x,y,10),(0,0,-1))
 if ok and o.name.startswith('S324 | ') and p.z>=ground(x,y)+.015:found+=1
assert found>=len(q['contact_probes'])*.8,(found,len(q['contact_probes']))
print('COLD VERIFIED',len(old),len(new),len(q['protected_route']),found,len(q['contact_probes']))
