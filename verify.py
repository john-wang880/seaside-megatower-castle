import bpy,sys,math,bmesh,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
q=json.loads(Path(sys.argv[-1]).read_text()); s=bpy.context.scene
add=[o for o in s.objects if o.name.startswith('S329 | ')]
assert len(add)==q['new_closed_meshes'] and len(s.objects)-len(add)==q['old_object_count']
for o in add:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
d=bpy.context.evaluated_depsgraph_get()
x0,y0=q['start']; length=q['length_m']
grades=[]
for u in [-.74,-.37,0,.37,.74]:
 prev=None
 for i in range(57):
  f=(i+.47)/58
  x=x0+.32*math.sin(f*math.pi)+.14*f+u;y=y0+length*f
  h,p,n,j,o,m=s.ray_cast(d,Vector((x,y,21.6)),Vector((0,0,-1)),distance=5)
  assert h and (o.name.startswith('S329 | Continuous') or (f<.04 and o.name=='S238 | Contour landing and walk')),(x,y,o.name if h else None)
  h2,*_=s.ray_cast(d,p+Vector((0,0,.047)),Vector((0,0,1)),distance=2)
  assert not h2,(x,y,p.z)
  if prev is not None:grades.append(abs(p.z-prev)/(length/58))
  prev=p.z
assert max(grades)<.36,max(grades)
print('COLD_VALIDATED',len(add),285,max(grades))
