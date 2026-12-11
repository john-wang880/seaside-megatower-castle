"""Reopen and verify static bedding, exposed rock crowns, and protected access envelope."""
import bpy,sys,bmesh,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;G=bpy.context.evaluated_depsgraph_get()
Q=json.loads(Path(sys.argv[-1]).read_text())
items=[o for o in S.objects if o.name.startswith('S314 |')]
assert len(items)==24 and len(S.objects)==Q['old_count']+24
assert sum(o.name.startswith('S313 |') for o in S.objects)==26
assert sum(o.name.startswith('S312 |') for o in S.objects)==150
for o in items:
 b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1;b.free()
v=[];f=[];namesByFace=[]
for o in items:
 j=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices);f.extend(tuple(j+i for i in p.vertices) for p in o.data.polygons);namesByFace.extend([o.name]*len(o.data.polygons))
bv=BVHTree.FromPolygons(v,f)
base=bpy.data.objects['V010 | headland with local stair-edge clearance'].evaluated_get(G)
TB=BVHTree.FromObject(base,G);TM=base.matrix_world.copy();TI=TM.inverted()
count=0
for r in Q['site_records']:
 x,y,z=r['seat']
 p,*_=TB.ray_cast(TI@Vector((x,y,74)),(TI.to_3x3()@Vector((0,0,-1))).normalized(),110)
 assert p is not None and (TM@p).z-z>=.62,(r['object'],p,z)
 count+=1
# Make a separate local BVH from old scene triangles, excluding render-hidden alternatives.
V=[];F=[]
area=((89.,107.),(-26.,4.1),(-3.,20.))
def relevant(bb):
 return all(max(p[i] for p in bb)>=a and min(p[i] for p in bb)<=b for i,(a,b) in enumerate(area))
for o in G.objects:
 if o.type!='MESH' or o.hide_render or o.hide_get() or o.name.startswith('S314 |'):continue
 m=o.matrix_world
 if not relevant([m@Vector(p) for p in o.bound_box]):continue
 me=o.to_mesh();me.calc_loop_triangles()
 vs=[m@v.co for v in me.vertices]
 for t in me.loop_triangles:
  q=[vs[i] for i in t.vertices]
  if relevant(q):
   j=len(V);V+=q;F.append((j,j+1,j+2))
 o.to_mesh_clear()
assert len(F)>100
PB=BVHTree.FromPolygons(V,F,all_triangles=True)
exposed=0;names=set();clear=0
for i in range(82):
 x=90.+.20*i
 for j in range(96):
  y=-25.4+.30*j
  p,_,ident,_=bv.ray_cast(Vector((x,y,17)),Vector((0,0,-1)),19)
  if p is None or p.z<.07:continue
  q,*_=PB.ray_cast(Vector((x,y,17)),Vector((0,0,-1)),19)
  if q is None or p.z>q.z+.014:
   exposed+=1;names.add(namesByFace[ident])
for i in range(28):
 y=-29+i*1.32
 for j in range(19):
  x=78.7+j*.60
  p,*_=bv.ray_cast(Vector((x,y,26)),Vector((0,0,-1)),10)
  assert p is None
  clear+=1
assert exposed>=1000 and len(names)>=18,(exposed,len(names))
assert max(p.y for p in v)<5 and max(p.z for p in v)<11
print(json.dumps(dict(bedded_pairs=count,exposed_grid_hits=exposed,visible_tongues=len(names),upper_slope_probes=clear,manifold_objects=len(items))))
