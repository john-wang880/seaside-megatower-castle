import bpy,sys,json,math,bmesh
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();q=json.loads(Path(sys.argv[-1]).read_text())
new=[o for o in s.objects if o.name.startswith('S335 | ')]
assert len(new)==q['new_closed_meshes'] and len(s.objects)==q['prior_objects']+len(new)
for o in new:
 b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges);b.free()
def ray(x,y,z,a,dis):
 h,p,n,i,o,m=s.ray_cast(d,Vector((x,y,z)),Vector(a),distance=dis)
 return p if h else None,o
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def center(y):return 80.74-.52*(1-smooth((y-16.1)/8.7))
n=0;step=0;near={}
for i in range(65):
 y=14.62+i*(12.03/64)
 for j in range(-4,5):
  x=center(y)+j*.242
  p,o=ray(x,y,29.25,(0,0,-1),.65)
  assert p and 28.797<=p.z<=28.855,(x,y,p,o)
  if 15.04<y<25.9:assert o.name.startswith('S335 | Continuous'),(x,y,p,o)
  head,oh=ray(x,y,p.z+.043,(0,0,1),2.03)
  assert head is None,(x,y,head,oh)
  if j in near:step=max(step,abs(p.z-near[j]))
  near[j]=p.z;n+=1
assert step<.018,step
pair=[]
for j in range(-5,6):
 x=80.74+j*.203
 a,_=ray(x,26.491,29.19,(0,0,-1),.64);b,_=ray(x,26.510,29.19,(0,0,-1),.64)
 assert a and b and abs(a.z-b.z)<.018,(a,b)
 pair.append(abs(a.z-b.z))
print('COLD_LIGHT_COURT',len(new),n,step,max(pair))
