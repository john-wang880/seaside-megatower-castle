import bpy,sys,json
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
r=[]
for (x0,x1,y0,y1) in [(14.67,16.28,60.76,65.07),(14.77,18.82,64.56,65.19),(17.5,18.85,61.33,64.34)]:
 for i in range(11):
  for j in range(17):
   x=x0+(x1-x0)*(i+.34)/11;y=y0+(y1-y0)*(j+.41)/17
   h,p,n,k,o,m=s.ray_cast(d,Vector((x,y,30.0)),Vector((0,0,-1)),distance=1.3)
   r.append([x,y,round(p.z,5) if h else None,o.name if h else None])
Path(sys.argv[-1]).write_text(json.dumps(r))
