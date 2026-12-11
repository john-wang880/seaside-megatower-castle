"""S302: a wind-shaped juniper transition from south-west grass to the existing forest."""
import bpy, bmesh, random, math, sys, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P=Path(sys.argv[-1]);dg=bpy.context.evaluated_depsgraph_get()
old={o.name:(o.data.name if o.data else None,o.hide_render,tuple(tuple(r) for r in o.matrix_world)) for o in bpy.data.objects};assert len(old)==13922
terrain=bpy.data.objects['V002 | western headland with solid rock shore']
bt=BVHTree.FromPolygons([terrain.matrix_world@v.co for v in terrain.data.vertices],[tuple(p.vertices) for p in terrain.data.polygons])
def land(x,y):
 q=bt.ray_cast(Vector((x,y,70)),Vector((0,0,-1)),100)[0]
 assert q is not None
 return q.z
sites=[(-185.0,-20.7,1.0),(-181.8,-16.8,.93),(-178.9,-19.6,.77),(-170.7,-15.3,.99),(-168.0,-12.3,1.06),(-157.8,-18.9,.86),(-152.8,-16.2,.75),(-149.8,-10.7,.92)]
checks=0
for x,y,k in sites:
 for j in range(12):
  xx=x+2.15*k*math.cos(j*math.tau/12)+.23;yy=y+1.5*k*math.sin(j*math.tau/12)
  q=S.ray_cast(dg,Vector((xx,yy,land(xx,yy)+2.5)),Vector((0,0,-1)))
  assert q[0] and q[1].z<land(xx,yy)+.58,(xx,yy,q[4].name if q[0] else '')
  checks+=1
routes=[]
for o in bpy.data.objects:
 if o.type=='MESH' and not o.hide_render and not o.name.startswith('V008 | coastal rock blades') and any(t in o.name.lower() for t in ('path','road','walkway','footway','stair','approach','paving')):
  vv=[o.matrix_world@v.co for v in o.data.vertices]
  if vv and min(v.x for v in vv)<-146 and max(v.x for v in vv)>-190:
   for p in vv:
    if -190<p.x<-146 and -25<p.y<-6:routes.append(p)
assert all((p.x-x)**2+(p.y-y)**2>(2.8*k)**2 for p in routes for x,y,k in sites)
def material(n,c):
 m=bpy.data.materials.new('S302 | '+n);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.91
 return m
mats=[material(n,c) for n,c in [('Juniper silver tips',(.257,.356,.247)),('Juniper dull green',(.136,.238,.151)),('Juniper blue shade',(.094,.192,.158)),('Juniper bright ends',(.326,.369,.198)),('Peeling reddish bark',(.238,.135,.074))]]
C=bpy.data.collections.new('S302 | Southwest juniper forest margin');S.collection.children.link(C)
class Gen:
 def __init__(self):self.v=[];self.f=[];self.mi=[]
 def raw(self,v,f,m):
  j=len(self.v);self.v.extend(v);self.f.extend(tuple(j+i for i in p) for p in f);self.mi.extend([m]*len(f))
 def twig(self,p,q,r1,r2,m=4):
  d=(q-p).normalized();u=d.cross(Vector((0,0,1)))
  if u.length<.01:u=d.cross(Vector((1,0,0)))
  u.normalize();v=d.cross(u);n=7
  pts=[a+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v) for a,r in ((p,r1),(q,r2)) for i in range(n)]
  self.raw(pts,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
 def leaflet(self,p,d,l,w,m):
  u=d.cross(Vector((0,0,1))).normalized()
  if u.length<.01:u=Vector((1,0,0))
  v=d.cross(u).normalized();u*=w;v*=w*.54
  self.raw([p-d*l,p+d*l,p+u,p+v,p-u,p-v],[(0,i,2+(i-1)%4) for i in range(2,6)]+[(1,2+(i-1)%4,i) for i in range(2,6)],m)
 def save(self,n):
  m=bpy.data.meshes.new(n);m.from_pydata(self.v,[],self.f)
  for x in mats:m.materials.append(x)
  for p,i in zip(m.polygons,self.mi):p.material_index=i
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));assert all(e.is_manifold for e in b.edges);b.to_mesh(m);b.free()
  ob=bpy.data.objects.new(n,m);C.objects.link(ob)
rng=random.Random(302)
anchored=[]
for idx,(x,y,k) in enumerate(sites):
 z=land(x,y); bed=Vector((x,y,z-.22));G=Gen(); H=Gen()
 G.twig(bed,Vector((x+.15*k,y,z+.43*k)),.075*k,.055*k)
 for j in range(9):
  a=j*math.tau/9+rng.uniform(-.22,.22)
  radius=k*rng.uniform(1.12,1.67)
  v=Vector((radius*math.cos(a),radius*.72*math.sin(a),0))
  trunk=Vector((x+.15*k,y,z+.42*k))
  elbow=Vector((x+.42*k,y,z+.67*k))+.45*v
  end=Vector((x+.79*k,y,z+.76*k))+v
  end.z=max(end.z,land(end.x,end.y)+.28)
  G.twig(trunk,elbow,.052*k,.027*k);G.twig(elbow,end,.028*k,.011*k)
  for sub in range(4):
   t=(sub+1)/4
   stem=elbow.lerp(end,.42*t+.36);m=stem+Vector((.32*k,rng.uniform(-.34,.34)*k,rng.uniform(.12,.28)*k))
   G.twig(stem,m,.014*k,.004*k)
   for n in range(37):
    po=m+Vector((rng.triangular(-.39,.46,.06)*k,rng.triangular(-.31,.31,0)*k,rng.triangular(-.27,.25,.02)*k))
    if po.z<land(po.x,po.y)+.06:continue
    d=Vector((1,rng.uniform(-1.15,1.15),rng.uniform(-.24,.65))).normalized()
    H.leaflet(po,d,k*rng.uniform(.089,.185),k*rng.uniform(.018,.038),rng.choices((0,1,2,3),(3,6,3,1))[0])
 G.save(f'S302 | buried stem and branch fan {idx+1}')
 H.save(f'S302 | silver windcomb crown {idx+1}')
 anchored.append([x,y,round(z,4)])
for n,v in old.items():
 o=bpy.data.objects[n];assert v==(o.data.name if o.data else None,o.hide_render,tuple(tuple(r) for r in o.matrix_world))
assert len(C.objects)==16
(P/'qa.json').write_text(json.dumps(dict(original_objects_retained=len(old),closed_new_meshes=len(C.objects),footprint_rays=checks,route_vertices_in_check_window=len(routes),root_penetration_m=.22,sites=anchored),indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(P/'candidate.blend'),compress=True)
