import bpy,sys,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();r=[]
for c,(x0,x1,y0,y1) in enumerate(((124.29,125.63,182.57,185.48),(126.13,127.73,185.6,187.21),(114.0,117.95,185.1,191.7))):
 for i in range(6):
  for j in range(17):
   x=x0+(x1-x0)*i/5;y=y0+(y1-y0)*j/16
   h,p,n,k,o,m=s.ray_cast(d,Vector((x,y,9.9)),Vector((0,0,-1)),distance=15)
   r.append([c,round(x,5),round(y,5),round(p.z,5) if h else None,o.name if h else None])
Path(sys.argv[-1]).write_text(json.dumps(r))
