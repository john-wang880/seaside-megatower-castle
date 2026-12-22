import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S550 | '

def digest():
 h=hashlib.sha256()
 for o in sorted(S.objects,key=lambda p:p.name):
  if o.name.startswith(P):continue
  h.update((o.name+'\0'+o.type+'\0'+(o.data.name if o.data else '')+'\0').encode());h.update(struct.pack('<16d',*(a for r in o.matrix_world for a in r)));h.update(bytes([o.hide_render,o.hide_viewport,o.hide_get()]))
  if o.type!='MESH':continue
  for c,k,n,t in ((o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')):
   ar=array.array(t,[0])*(len(c)*n);c.foreach_get(k,ar);h.update(ar)
  for m in o.material_slots:h.update(((m.material.name if m.material else '')+'\0').encode())
 return h.hexdigest()
def bvh(objs,bounds):
 def out(B):return any(max(p[i] for p in B)<a or min(p[i] for p in B)>b for i,(a,b) in enumerate(bounds))
 v=[];f=[];n=[]
 dg=bpy.context.evaluated_depsgraph_get()
 for ob in objs:
  if ob.type!='MESH' or ob.hide_render:continue
  M=ob.matrix_world
  if out([M@Vector(p) for p in ob.bound_box]):continue
  # Respect legacy masks: raw meshes can contain whole redundant wall copies.
  mesh=ob.evaluated_get(dg).data if ob.modifiers else ob.data
  u=[M@p.co for p in mesh.vertices];k=len(v);v.extend(u)
  for poly in mesh.polygons:
   if not out([u[i] for i in poly.vertices]):
    f.append(tuple(k+i for i in poly.vertices));n.append(ob.name)
 T=BVHTree.FromPolygons(v,f)
 def hit(p,d,s):
  q,_,i,_=T.ray_cast(Vector(p),Vector(d),s)
  return (tuple(round(v,6) for v in q),n[i]) if q else None
 return hit
from math import sin,cos,pi,sqrt
import random
C=None;M=[]
def mesh(n,V,F,K):
 d=bpy.data.meshes.new(P+n);d.from_pydata(V,[],F);d.update()
 for m in M:d.materials.append(m)
 for f,k in zip(d.polygons,K):f.material_index=k
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 o=bpy.data.objects.new(P+n,d);C.objects.link(o);return o
def loft(n,rows,k,wrap=False):
 N=len(rows[0]);L=len(rows)
 F=[];K=[]
 if not wrap:F.append(tuple(reversed(range(N))));K.append(k if isinstance(k,int) else k[0])
 for i in range(L if wrap else L-1):
  a=i*N;b=((i+1)%L)*N
  for j in range(N):
   j1=(j+1)%N;F.append((a+j,a+j1,b+j1,b+j));K.append(k if isinstance(k,int) else k[i%len(k)])
 if not wrap:F.append(tuple(range((L-1)*N,L*N)));K.append(k if isinstance(k,int) else k[-1])
 return mesh(n,[a for row in rows for a in row],F,K)
def box(n,a,b,c,d,e,f,k,h=.004):
 return loft(n,[[(a+r,c+r,z),(b-r,c+r,z),(b-r,d-r,z),(a+r,d-r,z)] for z,r in ((e,h),(e+h,0),(f-h,0),(f,h))],k)
def curve(n,path,thick,k,segs=12,w=1.0):
 rows=[]
 for j,p in enumerate(path):
  a=Vector(path[max(j-1,0)]);b=Vector(path[min(j+1,len(path)-1)])
  t=(b-a).normalized();u=t.cross(Vector((1,0,0))).normalized();v=u.cross(t).normalized();q=Vector(p)
  assert u.length>.8
  r=thick(j) if callable(thick) else thick
  rows.append([tuple(q+r*(u*cos(2*pi*i/segs)+v*w*sin(2*pi*i/segs))) for i in range(segs)])
 return loft(n,rows,k)
def spin(n,x,y,p,k,N=44,wrap=False):
 return loft(n,[[(x+r*cos(i*2*pi/N),y+r*sin(i*2*pi/N),z) for i in range(N)] for z,r in p],k,wrap)
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
R=((-141,-131),(-151.4,-143.0),(5.5,9.5))
old=[o for o in S.objects if not o.name.startswith(P)]
path=[o for o in old if o.name=='S199 | Windbreak to sea steps, continuous stone fines']
terrain=[o for o in old if o.name.startswith('V002 |')]
T=bvh(terrain,R);W=bvh(path,R);E=bvh([o for o in old if o not in path and o not in terrain],R)
def ground(x,y):
 d=T((x,y,9.2),(0,0,-1),3.7);assert d,(x,y);return d[0][2]
def road(x,y):
 return W((x,y,9.2),(0,0,-1),3.7)
Y0=-150.32;L=5.52
def road_edge(y):
 xs=[-140.65+i*.14 for i in range(66)]
 ids=[i for i,x in enumerate(xs) if road(x,y)]
 assert ids and max(ids)<len(xs)-1,(y,ids)
 a=xs[max(ids)];b=a+.14
 for _ in range(12):
  c=(a+b)/2
  if road(c,y):a=c
  else:b=c
 x=a-.045
 d=road(x,y);assert d
 return x,max(d[0][2],ground(x,y))
from functools import lru_cache
road_edge=lru_cache(maxsize=1024)(road_edge)
def width(t):
 return .13+1.89*sin(pi*t)**.76
def top(u,t):
 y=Y0+t*L;xc,z=road_edge(y);x=xc-.39+u*(width(t)+.39)
 g=ground(x,y)
 d=road(x,y) if x<xc+.04 else None
 if d and u<.34:z=d[0][2]
 # Shoulder rises smoothly with the hillside, keeping its inner run nearly flush with the stone-fines walk.
 return x,y,max(g+.028*(.4+.6*sin(pi*t)),z+.012+.027*u)+.010*sin(pi*t)*u
def sample(u,t):
 x,y,z=top(u,t)
 return x,y,z
def apron():
 V=[];F=[];K=[];N=43;M0=11;half=N*M0
 for side in (0,1):
  for i in range(N):
   t=i/(N-1)
   for k in range(M0):
    x,y,z=sample(k/(M0-1),t);V.append((x,y,ground(x,y)-.145 if side==0 else z))
 for side in (0,1):
  off=side*half
  for i in range(N-1):
   for j in range(M0-1):
    k=off+i*M0+j;F.append((k,k+1,k+M0+1,k+M0));K.append(0)
 for i in range(N-1):
  for j in (0,M0-1):
   k=i*M0+j;F.append((k,k+M0,k+M0+half,k+half));K.append(0)
 for i in (0,N-1):
  for j in range(M0-1):
   k=i*M0+j;F.append((k,k+1,k+1+half,k+half));K.append(0)
 return mesh('Terrain-bedded continuous passing bay',V,F,K)
def slab(n,u0,u1,t0,t1,k,zrise=.006,height=.07,kerb=False):
 ch=.11 if not kerb else .10
 Q=[(ch,0),(1-ch,0),(1,ch),(1,1-ch),(1-ch,1),(ch,1),(0,1-ch),(0,ch)]
 rows=[]
 for i,(v,z) in enumerate(((.88,.215 if zrise>.1 else -.045),(1,zrise),(.92,height))):
  row=[]
  for a,b in Q:
   u=(u0+u1)/2+(a-.5)*(u1-u0)*v;t=(t0+t1)/2+(b-.5)*(t1-t0)*v
   x,y,h=sample(u,t);row.append((x,y,h+z))
  rows.append(row)
 return loft(n,rows,[k,k,3 if kerb else k])
def build():
 global C,M
 C=bpy.data.collections.new(P+'Southwest sea-step walk | passing and resting bay');S.collection.children.link(C)
 for n,c,r in [('Dressed warm grey fines',(.396,.362,.294),.94),('Sea slate flagstone',(.298,.356,.352),.87),('Dark slate flagstone',(.235,.306,.304),.87),('Eased slate nosing',(.398,.449,.424),.82),('Warm weathering ashlar',(.374,.371,.314),.89),('Salt-bleached cap',(.518,.494,.402),.81)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;M.append(m)
 apron()
 g=random.Random(550)
 for i in range(10):
  a=.144+i*.0693;b=a+.0644
  # Staggered walking flagstones set low enough not to form a series of steps.
  split=.42+g.uniform(-.09,.09)
  for j,(u,v) in enumerate(((.09,split-.012),(split+.012,.765))):
   d=g.uniform(-.009,.009)
   slab(f'Low footworn slate {i+1}.{j+1}',u,v,a+d,b+d,[1,1,1,2,3][(i*7+j*3)%5],height=.037+g.uniform(0,.009))
 for i in range(6):
  a=.237+i*.085;b=a+.082
  slab(f'Dry ashlar curb body {i+1}',.808,.986,a,b,4,height=.253,kerb=True)
  slab(f'Broad seat-cap nosing {i+1}',.784,.999,a-.002,b+.001,5,zrise=.226,height=.306,kerb=True)
 for i in range(4):
  a=.161+i*.155;b=a+.036
  slab(f'Outer shingle locking stone {i+1}',.855,.979,a,b,4,height=.074)
def qa():
 ns=[o for o in S.objects if o.name.startswith(P)]
 assert len(ns)==37,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-8 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 N=bvh(ns,R);A0=bvh([o for o in ns if 'continuous passing' in o.name],R)
 c=0;legacy=0;walk=0;cross=[]
 for i in range(31):
  t=.055+i*.0295
  for u in (.17,.37,.59,.79,.95):
   x,y,z=sample(u,t);g=ground(x,y)
   assert A0((x,y,z+.11),(0,0,-1),.19),(t,u)
   assert A0((x,y,g-.19),(0,0,1),.19),(t,u)
   q=E((x,y,z+.42),(0,0,-1),.75);assert not q,(t,u,q)
   c+=1
  for dx in (.46,.55,.72,1.0,1.3,1.5):
   y=Y0+t*L;x=road_edge(y)[0]-dx
   assert road(x,y)
   assert not N((x,y,8.6),(0,0,-1),3.045),(t,dx)
   walk+=1
  xx,yy,zz=sample(.02,t);xe,ze=road_edge(yy);cross.append(abs(zz-ze))
 assert max(cross)<.082
 for i in range(1,7):
  # Each cap plate's lower layer is embedded into its curb body.
  body=next(o for o in ns if o.name==P+f'Dry ashlar curb body {i}')
  cap=next(o for o in ns if o.name==P+f'Broad seat-cap nosing {i}')
  assert min(v.co.z for v in cap.data.vertices)<max(v.co.z for v in body.data.vertices)
 return dict(stage='S550',closed_parts=len(ns),terrain_fit_and_prior_feature_exclusions=c,old_main_passage_samples=walk,maximum_measured_walk_join_lip_m=round(max(cross),4),linked_surface=True,retained_scene_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['retained_scene_digest']==h
if not verify:
 S['S550 Southwest sea-step passing bay']='Ground-fitted flagstone widening off the existing walk with a low landward seat curb and a preserved through line; added geometry only. No actual walking controller.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
