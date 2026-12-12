import bpy,sys,json
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();r=[]
for i in range(33):
 y=26.61+i*.26
 for j in range(13):
  x=79.47+j*.211
  h,p,n,i,o,m=s.ray_cast(d,Vector((x,y,30.88)),Vector((0,0,-1)),distance=2.24)
  r.append([x,y,float(p.z) if h else None,o.name if h else None])
Path(sys.argv[-1]).write_text(json.dumps(r))
