import bpy,bmesh,sys,math,json
from pathlib import Path
from mathutils import Vector
q=json.loads(Path(sys.argv[-1]).read_text())
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
new=[o for o in s.objects if o.name.startswith('S330 | ')]
assert len(new)==q['closed_new_meshes'] and len(s.objects)-len(new)==q['prior_objects']
for o in new:
 b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges);b.free()
def ray(v,delta,dist):return s.ray_cast(d,Vector(v),Vector(delta),distance=dist)
count=0
for i in range(33):
 for u in [-.64,-.44,-.19,0,.25,.46,.67]:
  if i<=25:
   t=(i+.25)/26*math.pi/2
   x=3.16+(1.29+u)*math.sin(t); y=39.29-(1.29+u)*math.cos(t)
  else:x=4.45+u;y=39.29+(i-25)*.127
  h,p,n,j,o,m=ray((x,y,29.10),(0,0,-1),.15)
  assert h and 28.999<p.z<29.026 and n.z>.90,(x,y,h,p,n,o)
  h2,*_=ray((x,y,p.z+.034),(0,0,1),2.00)
  assert not h2,(x,y)
  count+=1
widths=[]
for j in range(12):
 z=29.07+j*.173
 a=ray((4.45,39.55,z),(-1,0,0),1.05)
 b=ray((4.45,39.55,z),(1,0,0),1.05)
 assert a[0] and b[0]
 widths.append(b[1].x-a[1].x)
assert min(widths)>=1.708,widths
print('VERIFIED_PORTAL',len(new),count,min(widths))
