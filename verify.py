"""Check exact hillside references and reopen the oak-free cypress fringe."""
import bpy,bmesh,sys,json
from mathutils import Vector as V
s=bpy.context.scene;D=bpy.context.evaluated_depsgraph_get()
src,out=sys.argv[sys.argv.index('--')+1:]
a=json.load(open(src))
def center(o,lo,hi):
 return sum((o.matrix_world@v.co for v in o.data.vertices[lo:hi]),V((0,0,0)))/(hi-lo)
count=0; maxlean=0; height=[]
for i,(x,y,z,h,roots) in enumerate(a['layout'],1):
 o=s.objects[f'S339 | Wind-leaning cypress trunk {i:02d}']
 p=center(o,0,13);q=center(o,len(o.data.vertices)-13,len(o.data.vertices))
 assert abs(p.x-x)<.023 and abs(p.y-y)<.023 and p.z<z-.15 and q.z>z+4.6,(i,p,q)
 height.append(round(q.z-z,4));maxlean=max(maxlean,q.y-y)
 for j,r in enumerate(roots,1):
  o=s.objects[f'S339 | Site-seated root {i:02d}-{j}']
  c=center(o,len(o.data.vertices)-8,len(o.data.vertices))
  assert abs(c.x-r[-1][0])<.02 and abs(c.y-r[-1][1])<.02 and c.z<r[-1][2]-.14 and c.z>r[-1][2]-.25,(i,j,c,r[-1])
  count+=1
for x,y,n,z in a['reference_strip']:
 ok,p,_,_,o,_=s.ray_cast(D,V((x,y,60)),V((0,0,-1)),distance=69)
 q=[o.name,round(p.z,5)] if ok else [None,None]
 assert q==[n,z],(x,y,q,n,z)
objs=[o for o in s.objects if o.name.startswith('S339 | ')]
assert len(objs)==a['new_count']
for o in objs:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-7,o.name;bm.free()
stats=dict(new_trees=len(height),root_endpoint_checks=count,new_closed_parts=len(objs),old_hillside_strip_checks=len(a['reference_strip']),trunk_heights_m=height,maximum_modelled_downwind_lean_m=round(maxlean,4),total_scene_objects=len(s.objects))
json.dump(stats,open(out,'w'),indent=2,sort_keys=True);print(stats)
