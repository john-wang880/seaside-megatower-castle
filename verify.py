import bpy,bmesh,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
q=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text()); c=bpy.data.collections['S322 | Amber birches of the western woodland arrival']
assert len(c.objects)==2*q['rooted_trees'] and len(bpy.data.objects)==q['original_objects']+len(c.objects)
for o in c.objects:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
host=bpy.data.objects[q['source']]
b=BVHTree.FromPolygons([host.matrix_world@v.co for v in host.data.vertices],[list(f.vertices) for f in host.data.polygons])
n=0
for x,y,z,h in q['roots']:
 hit=b.ray_cast(Vector((x,y,57)),Vector((0,0,-1)),24)[0];assert hit and abs(hit.z-z)<1e-4
 stems=[o for o in c.objects if 'trunks' in o.name and any((v.co-Vector((x,y,z-.19))).length<.15 for v in o.data.vertices)]
 assert len(stems)==1 and min(v.co.z for v in stems[0].data.vertices)<z-.12;n+=1
assert all(v.co.y>67.52 for o in c.objects for v in o.data.vertices)
print('S322 cold geometry, independently regrounded roots:',n)
