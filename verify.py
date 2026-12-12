import bpy,sys,json,math,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();q=json.loads(Path(sys.argv[-1]).read_text())
new=[o for o in s.objects if o.name.startswith('S334 | ')]
assert len(new)==q['new_closed_meshes'] and len(s.objects)==q['prior_objects']+len(new)
t=bpy.data.objects['V002 | western headland with solid rock shore'];G=BVHTree.FromPolygons([t.matrix_world@v.co for v in t.data.vertices],[tuple(f.vertices) for f in t.data.polygons])
def floor(x,y):
 p,*_=G.ray_cast(Vector((x,y,50)),Vector((0,0,-1)),47)
 assert p is not None
 return p.z
n=0;seats=0
for o in new:
 b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges);b.free()
 if 'grounded leader' in o.name or 'exposed root' in o.name:
  lo=min((v.co for v in o.data.vertices),key=lambda p:p.z-floor(p.x,p.y))
  assert lo.z<=floor(lo.x,lo.y)-.045,(o.name,lo)
  seats+=1
for i in range(61):
 y=10.7+i*.257
 center=-132.63+.075*(y-17)+.32*math.sin((y-14)*.32)
 for j in range(-4,5):
  x=center+j*.30;z=floor(x,y)
  h,p,a,b,o,m=s.ray_cast(d,Vector((x,y,z+.055)),Vector((0,0,1)),distance=1.98)
  assert not (h and o.name.startswith('S334 | ')),(x,y,p,o)
  n+=1
assert seats==42
print('COLD_ALDER_EDGE',len(new),seats,n)
