import bpy,sys,json,bmesh,math
from mathutils import Vector
from pathlib import Path
q=json.loads(Path(sys.argv[-1]).read_text());s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
new=[o for o in s.objects if o.name.startswith('S333 | ')]
assert len(new)==q['new_closed_meshes'] and len(s.objects)==q['prior_objects']+len(new)
for o in new:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
def ray(x,y,z,di,L):
 h,p,n,k,o,m=s.ray_cast(d,Vector((x,y,z)),Vector(di),distance=L)
 return (p,o) if h else (None,None)
fa=0
for i in range(17):
 for j in range(18):
  x=17.65+1.17*(i+.21)/17;y=61.91+2.66*(j+.43)/18
  p,o=ray(x,y,29.72,(0,0,-1),1.1)
  assert p and abs(p.z-29.008)<.003 and o.name=='S89 | owners bedroom floor border',(x,y,p,o)
  head,o=ray(x,y,p.z+.045,(0,0,1),1.99)
  assert head is None,(x,y,head,o)
  fa+=1
checks=[]
for i in range(8):
 for j in range(7):
  x=19.325-.076+i*.152/7;y=63.24-.105+j*.21/6
  p,o=ray(x,y,30.18,(0,0,-1),.62)
  assert p and 'Open glazed earthenware' in o.name or p and 'drain medallion' in o.name,(p,o)
  assert 29.735<p.z<29.785,(p,o)
  checks.append(p.z)
for i in range(11):
 y=62.45+(64.02-62.45)*i/10
 p,o=ray(18.75,y,29.065,(1,0,0),1.3)
 assert p and o.name.startswith('S333 | Continuous floor'),(p,o)
print('COLD_WASH_BAY',len(new),fa,len(checks),max(checks)-min(checks))
