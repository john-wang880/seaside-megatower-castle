import bpy,sys,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
r=[]
for i in range(34):
 y=-23.52-i*.104
 # Approximate observed centre of the original S98 diagonal approach.
 x0=-67.63+i*.103
 for u in [-.35,0,.35]:
  x=x0+u
  h,p,n,k,o,m=s.ray_cast(d,Vector((x,y,21.05)),Vector((0,0,-1)),distance=4)
  g=o.name if h else None
  ho,po,no,ko,oo,mo=s.ray_cast(d,p+Vector((0,0,.04)),Vector((0,0,1)),distance=1.97) if h else (False,None,None,None,None,None)
  r.append([x,y,round(p.z,5) if h else None,g,oo.name if ho else None])
Path(sys.argv[-1]).write_text(json.dumps(r))
