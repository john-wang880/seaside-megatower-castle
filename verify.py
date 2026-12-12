import bpy,bmesh,sys,pathlib,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
q=json.loads(pathlib.Path(sys.argv[-1]).read_text());s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
p='S325 | ';old=sorted(o.name for o in s.objects if not o.name.startswith(p))
assert len(old)==q['old_count'] and hashlib.sha256('\n'.join(old).encode()).hexdigest()==q['old_hash']
new=[o for o in s.objects if o.name.startswith(p)]
assert len(new)==q['added']==192,(len(new),q['added'])
terrain=bpy.data.objects[q['terrain']];T=BVHTree.FromObject(terrain,dg);I=terrain.matrix_world.inverted()
def g(x,y):
 h,*_=T.ray_cast(I@Vector((x,y,60)),I.to_3x3()@Vector((0,0,-1)));assert h is not None
 return (terrain.matrix_world@h).z
from mathutils.kdtree import KDTree
trail=next(o for o in s.objects if o.name.startswith('S199 | Windbreak to sea steps'))
vs=[trail.matrix_world@v.co for v in trail.data.vertices]
flat=KDTree(len(vs))
for i,v in enumerate(vs):flat.insert((v.x,v.y,0),i)
flat.balance()
mind=min(flat.find((v.co.x,v.co.y,0))[2] for o in new for v in o.data.vertices)
assert mind>1.0,mind
print('TRAIL SAMPLE MIN XY',round(mind,4))
roots=0;seen=0
for o in new:
 b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0;b.free()
 if 'Rooted young' in o.name or 'lateral root' in o.name:
  c=[v.co.z-g(v.co.x,v.co.y) for v in o.data.vertices]
  assert min(c)<-.02 and max(c)>.1,(o.name,min(c),max(c))
  roots+=1
for x,y,z,n in q['route']:
 k,h,no,i,o,m=s.ray_cast(dg,(x,y,32),(0,0,-1));assert k and o.name==n and abs(h.z-z)<2.e-5
assert len(q['route'])>=10,len(q['route'])
for c,r in zip(q['centerline'],q['log_r']):
 x,y,z=c;k,h,no,i,o,m=s.ray_cast(dg,(x,y,z+2),(0,0,-1))
 if k and o.name.startswith(p) and h.z>=z+r*.45:seen+=1
assert seen>=16,seen
print('COLD VERIFIED',len(old),len(new),len(q['route']),roots,seen)
