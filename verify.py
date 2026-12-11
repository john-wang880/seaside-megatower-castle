import bpy,sys,json,bmesh
from mathutils.bvhtree import BVHTree
from pathlib import Path
q=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
c=bpy.data.collections['S317 | South meadow coast-path resting bay']; p=next(o for o in bpy.data.objects if 'continuous stone fines' in o.name)
assert len(bpy.data.objects)==q['scene_objects']==q['previous_objects']+len(c.objects)
assert len(c.objects)==q['new_closed_solids']
assert any(o.name.startswith('S316 |') for o in bpy.data.objects) and any(o.name.startswith('S176 |') for o in bpy.data.objects)
for o in c.objects:
 bm=bmesh.new();bm.from_mesh(o.data)
 assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges);bm.free()
pt=BVHTree.FromPolygons([p.matrix_world@v.co for v in p.data.vertices],[tuple(f.vertices) for f in p.data.polygons])
ss=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); sg=q['edge_sign']
def sr(x,y):
 z=18.
 for tries in range(12):
  h,co,no,fi,o,ma=ss.ray_cast(dg,(x,y,z),(0,0,-1),distance=20)
  assert h
  if not o.name.startswith('S104 | old meadow exact outside scoped grass tips'):return co.z,o.name
  z=co.z-.0005
 raise AssertionError((x,y,'grass stack'))
n=0
for i in range(31):
 y=q['site_y']-2.14+4.28*i/30
 hits=[x/10 for x in range(-1665,-1290) if pt.ray_cast((x/10,y,18),(0,0,-1),20)[0] is not None]
 e=(max(hits) if sg>0 else min(hits));near,nm=sr(e-.30*sg,y)
 assert nm==p.name
 for d in (.21,.47,.73,.99,1.19):
  z,nm=sr(e+d*sg,y);assert nm.startswith('S317 |') and abs(z-near)<.25,(i,d,z,near,nm);n+=1
print(f'S317 verified from cold restore: {n} bay probes, 31 route probes, all solids manifold.')
