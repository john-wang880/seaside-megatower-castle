import bpy,bmesh,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
q=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text());c=bpy.data.collections['S323 | Watch relief chart and dispatch station']
assert len(bpy.data.objects)==q['old_objects']+len(c.objects) and len(c.objects)==q['manifold_new_meshes']
for o in c.objects:
 b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0;b.free()
 assert all(33.77<v.co.x<34.15 and 52.66<v.co.y<55.405 for v in o.data.vertices)
chart=bpy.data.objects['S323 | terrain-cast continuous relief chart']
assert len(chart.data.vertices)==2*q['terrain_samples'] and len(set(f.material_index for f in chart.data.polygons))==5
v=[o.co for o in chart.data.vertices];f=[list(p.vertices) for p in chart.data.polygons];b=BVHTree.FromPolygons(v,f)
hits=[]
for i in range(16):
 for j in range(9):
  r=b.ray_cast(Vector((34.22,52.96+i*.140,47.32+j*.144)),Vector((-1,0,0)),.27)[0]
  assert r;hits.append(r.x)
assert max(hits)-min(hits)>.033
assert bpy.data.objects.get('S91 | duty handover table top')
print('Verified terrain shape and five bands, independent chart probes:',len(hits))
