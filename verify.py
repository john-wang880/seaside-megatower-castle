import bpy,sys,json,math,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
q=json.loads(Path(sys.argv[-1]).read_text())
assert len(s.objects)==q['prior_objects']+q['new_closed_meshes']
t=bpy.data.objects['V002 | western headland with solid rock shore']
T=BVHTree.FromPolygons([t.matrix_world@v.co for v in t.data.vertices],[tuple(f.vertices) for f in t.data.polygons])
new=[x for x in s.objects if x.name.startswith('S331 | ')]
assert len(new)==q['new_closed_meshes']
def ray(p,di,dis):
 h,v,n,i,o,m=s.ray_cast(d,Vector(p),Vector(di),distance=dis)
 return (v,o) if h else (None,None)
for o in new:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
 if 'Bearing pier' in o.name:
  a,b=[tuple(fn((o.matrix_world@v.co)[i] for v in o.data.vertices) for i in range(3)) for fn in (min,max)]
  surf,*_=T.ray_cast(Vector(((a[0]+b[0])/2,(a[1]+b[1])/2,22)),Vector((0,0,-1)),5)
  assert surf and a[2]<surf.z-.15 and b[2]>=19.94,(o.name,a,b,surf)
gr=[]; rise=[]
def check(points,kind):
 for series in points:
  before=None
  for x,y in series:
   p,o=ray((x,y,21.0),(0,0,-1),3)
   assert p is not None and o.name.startswith(('S331 | '+kind,'S331 | Dressed structural')),(x,y,p,o)
   obstruction,n=ray((x,y,p.z+.042),(0,0,1),1.98)
   assert obstruction is None,(x,y,obstruction,n)
   if before:
    x0,y0,z0=before
    if kind=='Primary west': gr.append(abs(p.z-z0)/math.hypot(x-x0,y-y0))
    else: rise.append(abs(p.z-z0))
   before=(x,y,p.z)
west=[[(-68.12+3.45*(i+.3)/32,-22.54+u) for i in range(32)] for u in [-.49,-.245,0,.245,.49]]
south=[[(-64.10+u,-26.10+2.24*(i+.3)/28) for i in range(28)] for u in [-.46,-.23,0,.23,.46]]
check(west,'Primary west');check(south,'South return')
assert max(gr)<.48,max(gr)
assert max(rise)<.19,max(rise)
for i in range(18):
 for j in range(16):
  x=-65.16+2.09*(i+.4)/18;y=-24.33+2.28*(j+.5)/16
  p,o=ray((x,y,21),(0,0,-1),2)
  assert p and o.name.startswith('S331 | Dressed structural'),(p,o,x,y)
  assert ray((x,y,p.z+.04),(0,0,1),2.0)[0] is None,(x,y)
  roof,n=ray((x,y,p.z+2.07),(0,0,1),.93)
  assert roof and n.name.startswith('S331 | '),(x,y,roof,n)
print('COLD_SHELTER_PASS',len(new),300,288,max(gr),max(rise))
