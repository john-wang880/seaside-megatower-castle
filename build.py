import bpy,bmesh,sys,json,math,random,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(sys.argv[-1]);rnd=random.Random(298901)
dg=bpy.context.evaluated_depsgraph_get()
old={o.name:o.matrix_world.copy() for o in bpy.data.objects}
terrain=next(o for o in bpy.data.objects if "western headland with solid rock shore" in o.name)
assert not terrain.hide_render
bvh=BVHTree.FromObject(terrain,dg);inv=terrain.matrix_world.inverted()
def z(x,y):
 hit,*_=bvh.ray_cast(inv@Vector((x,y,180)),inv.to_3x3()@Vector((0,0,-1)),350)
 return (terrain.matrix_world@hit).z if hit is not None else -200
# Compile relevant route footprints and existing wood bounding boxes for conservative plan clearance.
def bounds(o): 
 pts=[o.matrix_world@Vector(k) for k in o.bound_box]
 return tuple((min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3))
treecol=bpy.data.collections.get("S276 | North shelf rowans")
if treecol is None:treecol=next(c for c in bpy.data.collections if c.name.startswith("S276"))
t=[]
for o in treecol.objects:
 b=bounds(o);t.append(((b[0][0]+b[0][1])/2,(b[1][0]+b[1][1])/2))
routes=[];rowan_count=len(t);route_bboxes=0
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render or not any(k in o.name.lower() for k in ('footpath','paving','stair core','walkway','arrival path','meadow path','path foundation','path deck','stone steps')):continue
 b=bounds(o)
 route_bboxes+=1
 if b[0][1]<-208 or b[0][0]>-147 or b[1][1]<76 or b[1][0]>127:continue
 v=np.array([o.matrix_world@x.co for x in o.data.vertices],dtype=float)
 routes.extend(v[(v[:,0]>-208)&(v[:,0]<-147)&(v[:,1]>76)&(v[:,1]<127),:2].tolist())
rt=np.asarray(routes) if routes else np.zeros((0,2))
chosen=[]
for target in [(-188,96),(-180,103),(-176,94)]:
 cand=[]
 for j in range(2000):
  x=target[0]+rnd.uniform(-5,5);y=target[1]+rnd.uniform(-5,5);r=rnd.uniform(.38,.58);l=rnd.uniform(4.8,7.2)
  a=rnd.uniform(-.5,1.25);ux,uy=math.cos(a),math.sin(a)
  xy=np.array([(x+ux*l*(i/10-.5),y+uy*l*(i/10-.5)) for i in range(11)])
  if any(math.hypot(x-q['center'][0],y-q['center'][1])<7.0 for q in chosen):continue
  if any(math.hypot(u-tx,v-ty)<1.8 for u,v in xy for tx,ty in t):continue
  if len(rt) and float(((xy[:,None]-rt[None,:])**2).sum(2).min())<3.0**2:continue
  zs=np.array([z(u,v) for u,v in xy])
  if min(zs)<5 or max(zs)-min(zs)>3.3:continue
  fit=np.linspace(zs[0],zs[-1],11)
  dlt=fit-zs
  if np.max(abs(dlt))>.54*r:continue
  score=math.hypot(x-target[0],y-target[1])+.9*np.max(abs(dlt))-.11*l
  cand.append((score,dict(center=[x,y],r=r,l=l,ux=ux,uy=uy,ends=[float(zs[0]+r*.46),float(zs[-1]+r*.37)],surface=[float(v) for v in zs],samples=xy.tolist())))
 assert cand,target
 chosen.append(min(cand,key=lambda k:k[0])[1])
c=bpy.data.collections.new("S298 | Western rowan shelf nurse logs")
bpy.context.scene.collection.children.link(c)
def mat(n,col):
 a=bpy.data.materials.new("S298 | "+n);a.diffuse_color=(*col,1);a.use_nodes=True
 p=a.node_tree.nodes.get("Principled BSDF");p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=.92
 return a
mats=[mat(n,v) for n,v in [
 ("furrow umber",(.139,.088,.050)),("dry bark",(.233,.153,.088)),("wet bark",(.087,.059,.041)),("ocher sapwood",(.51,.311,.152)),("dark ringwood",(.32,.177,.084)),("golden heartwood",(.60,.390,.194)),("moss deep",(.129,.223,.065)),("moss light",(.30,.393,.114)),("bracket honey",(.55,.285,.093)),("bracket ivory rim",(.732,.557,.279)),("fresh young leaves",(.30,.41,.11))]]
def make(n,V,F,I):
 bm=bmesh.new();vv=[bm.verts.new(v) for v in V]
 for face,i in zip(F,I):bm.faces.new([vv[k] for k in face]).material_index=i
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);assert all(e.is_manifold for e in bm.edges),n
 assert bm.calc_volume()>.0000001,n;mesh=bpy.data.meshes.new(n);bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new(n,mesh);c.objects.link(o)
 for m in mats:mesh.materials.append(m)
 return o
def radial(n,profile,A,B,slots,rough=.08,N=18,axisRings=False):
 A,B=Vector(A),Vector(B);d=B-A;w=d.normalized();j=w.cross(Vector((0,0,1)))
 if j.length<.001:j=w.cross(Vector((1,0,0)))
 j.normalize();k=w.cross(j).normalized()
 V=[];F=[];I=[]
 ridges=[rnd.uniform(1-rough,1+rough) for i in range(N)]
 for t,R in profile:
  for i in range(N):
   a=i*math.tau/N;rho=R*ridges[i]*rnd.uniform(.97,1.03)
   V.append(A+d*t+(math.cos(a)*j+math.sin(a)*k)*rho)
 for s in range(len(profile)-1):
  for i in range(N):
   q=s*N+i;nn=s*N+(i+1)%N;F.append([q,nn,nn+N,q+N]);I.append(slots[s] if slots[s] is not None else (2 if i%4==0 else 1 if i%3==0 else 0))
 F.extend([list(reversed(range(N))),list(range(len(V)-N,len(V)))]);I.extend([slots[0] or 0,slots[-1] or 0])
 return make(n,V,F,I)
def ell(n,p,scale,slot):
 bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
 bm.transform(Matrix.Translation(Vector(p))@Matrix.Diagonal((*scale,1)))
 vertices=list(bm.verts);i={v:k for k,v in enumerate(vertices)}
 V=[v.co[:] for v in vertices];F=[[i[v] for v in f.verts] for f in bm.faces];bm.free()
 return make(n,V,F,[slot]*len(F))
samples=0
for idx,log in enumerate(chosen):
 name=f"S298 | windthrow {idx+1}"
 xy=log['samples'];r=log['r'];A=Vector((*xy[0],log['ends'][0]));B=Vector((*xy[-1],log['ends'][1]))
 direction=(B-A).normalized(); side=Vector((-direction.y,direction.x,0)).normalized()
 # Concentric end-grain bands are part of each watertight truncated trunk, not stacked discs.
 profile=[(-.007,r*.27),(-.006,r*.44),(-.005,r*.57),(-.004,r*.69),(0,r*.96),(.14,r),(.28,r*.98),(.47,r*.93),(.65,r*.88),(.83,r*.83),(1,r*.78),(1.004,r*.63),(1.008,r*.49),(1.013,r*.36),(1.017,r*.21)]
 radial(name+" closed fluted trunk",profile,A,B,[5,4,3,4,None,None,None,None,None,None,3,4,3,5],.15,26)
 for t in (.25,.54,.73):
  sgn=1 if rnd.random()<.5 else -1;p=A.lerp(B,t)+side*sgn*r*.39+Vector((0,0,r*.25))
  tip=p+side*sgn*r*rnd.uniform(.65,1.16)+Vector((0,0,r*.9))
  radial(name+" snapped branch stub "+str(t),[(0,r*.32),(.45,r*.24),(1,r*.11),(1.03,r*.075)],p,tip,[0,1,3],.16,11)
 for k in range(10):
  t=.10+.83*k/9+.015*rnd.random();p=A.lerp(B,t);off=r*rnd.uniform(-.55,.55)
  rho=r*(1-.21*t)
  p+=side*off+Vector((0,0,math.sqrt(max(.02,rho**2-off**2))*.87))
  ell(name+f" upper moss lobe {k}",p,(r*.44,r*.36,r*.115),6+k%2)
 for k in range(5):
  t=rnd.uniform(.25,.82);p=A.lerp(B,t);sgn=1
  p+=side*r*(.86-.12*t)+Vector((0,0,r*rnd.uniform(.16,.46)))
  ell(name+f" amber bracket {k}",p,(.08+r*.18,.11+r*.15,.034),8+k%2)
 for j,(u,v) in enumerate(xy):
  ctr=A.lerp(B,j/10).z
  assert ctr-z(u,v)<r*(1-j/10*.23)*.95,(j,log)
  samples+=1
bpy.context.view_layer.update()
assert len(old)==13679 and all(bpy.data.objects[k].matrix_world==v for k,v in old.items())
def rounded(v):
 if isinstance(v,float):return round(v,5)
 if isinstance(v,list):return [rounded(x) for x in v]
 if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
 return v
(D/'qa.json').write_text(json.dumps(dict(stage='S298',previous_objects=len(old),closed_meshes=len(c.objects),trunks=3,ground_axis_samples=samples,route_vertices_checked=len(rt),route_vertex_clearance_m=3,rowan_root_centers_checked=rowan_count,route_bounds_checked=route_bboxes,placement=rounded(chosen)),indent=2)+"\n")
bpy.ops.wm.save_as_mainfile(filepath=str(D/'candidate.blend'),compress=True)
