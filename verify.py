"""Reopen independent checks for the S313 addition; takes the published QA file."""
import bpy,sys,bmesh,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
S=bpy.context.scene;G=bpy.context.evaluated_depsgraph_get()
q=json.loads(Path(sys.argv[-1]).read_text())
O=[o for o in S.objects if o.name.startswith('S313 |')]
assert len(O)==26 and len(S.objects)==q['retained_objects']+len(O)
assert sum(o.name.startswith('S312 |') for o in S.objects)==150
assert sum(o.name.startswith('S311 |') for o in S.objects)==32
for o in O:
 b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0;b.free()
v=[];F=[]
for o in O:
 k=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices);F.extend(tuple(k+i for i in p.vertices) for p in o.data.polygons)
B=BVHTree.FromPolygons(v,F)
t=[];supports=0
for a in q['trees']:
 x,y=a['xy'];z=a['ground_z'];h=a['height']
 for u,w,gz in a['roots']:
  hit,p,_,_,o,_=S.ray_cast(G,(u,w,gz+.36),(0,0,-1),distance=.67)
  assert hit and p.z>=gz-.03 and p.z<=gz+.24
  supports+=1
 o,p,_,_=B.ray_cast(Vector((x,y,z+.15)),Vector((0,0,-1)),1.0)
 assert o is not None and p is not None and abs(o.z-z)<.31,(x,y,z,o)
 t.append(h)
assert max(t)>7.9 and min(t)<4.5
path=bpy.data.objects['S199 | Windbreak to sea steps, continuous stone fines']
checks=0
for i,vert in enumerate(path.data.vertices):
 if i%2:continue
 p=path.matrix_world@vert.co
 for dx in (-.4,0.,.4):
  hit,*_=B.ray_cast(p+Vector((dx,0,.025)),Vector((0,0,1)),3.5)
  assert hit is None
  checks+=1
assert checks>=400
print(json.dumps(dict(trees=len(t),closed_objects=len(O),root_ground_checks=supports,trail_clearance_rays=checks,heights_m=[min(t),max(t)])))
