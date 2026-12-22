import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S548 | '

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
from math import sin,cos,pi,sqrt,exp as math_exp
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
R=((-46.7,-38.5),(-124.8,-117.9),(2.05,5.65))
old=[o for o in S.objects if not o.name.startswith(P)]
terrain=[o for o in old if o.name.startswith('V002 |')]
T=bvh(terrain,R); O=bvh([o for o in old if o not in terrain],R)
def ground(x,y):
 q=T((x,y,5.6),(0,0,-1),3.6)
 assert q,(x,y)
 return q[0][2]
def center(j,t):
 return -43.65+j*.82+.28*sin(pi*t)+.110*t, -123.94+(3.17-.28*j)*t+j*.23
def rib(j,t):
 return (.10+(.27-.045*j)*sin(pi*t)**.83)*(1+.16*sin(7*pi*t+j))*(1-.24*j*math_exp(-((t-.52)/.12)**2))
def surface(x,y,j,t):
 u,v=center(j,t);d=abs(x-u)/rib(j,t)
 return ground(x,y)+(.023+.085*sin(pi*t)**.87)*max(.025,1-d*d)
def band(j):
 V=[];F=[];K=[];N=31;L=11
 for side in (0,1):
  for i in range(N):
   t=i/(N-1);x,y=center(j,t)
   for k in range(L):
    w=(k-5)/5;u=x+w*rib(j,t)
    z=ground(u,y)-.061 if side==0 else surface(u,y,j,t)+.006*sin(i*.76+k*.93)
    V.append((u,y,z))
 for side in (0,1):
  off=side*N*L
  for i in range(N-1):
   for k in range(L-1):
    b=off+i*L+k;F.append((b,b+1,b+L+1,b+L));K.append(5 if side==0 else (0 if k in (0,9) or sin(i*.49+k*.39+j)+.42*sin(i*.81-k*.87) < .49 else 1))
 a=N*L
 for i in range(N-1):
  for k in (0,L-1):
   b=i*L+k;F.append((b,b+L,b+L+a,b+a));K.append(0)
 for i in (0,N-1):
  for k in range(L-1):
   b=i*L+k;F.append((b,b+1,b+1+a,b+a));K.append(0)
 return mesh(f'Banked shell-grit crest {j+1}',V,F,K)
def pebble(i,x,y,z,a,b,k,phase):
 pts=[(.91,-.42),(1,.24),(.52,.9),(-.43,1),(-.91,.45),(-.85,-.63),(.18,-.95)]
 rows=[]
 for h,s,u in ((-.038,.82,0),(.009,1.,0),(.049,.86,.009),(.069,.53,-.004)):
  rows.append([(x+u+s*(a*p*cos(phase)-b*q*sin(phase)),y+s*(a*p*sin(phase)+b*q*cos(phase)),z+h+.006*cos(ii*2.3)) for ii,(p,q) in enumerate(pts)])
 return loft(f'Rounded slate and shell shingle {i+1:02d}',rows,[k,k,1 if k==2 and i%3==0 else k,k])
def shell(i,x,y,z,a,b,angle):
 # Inner and outer caps share a closed lip; upper cap is an actual hollow depression.
 rings=[];N=38
 for r,zz in ((.035,-.022),(.18,-.029),(.46,-.019),(.78,-.005),(1,.024),(1,.037),(.80,.022),(.50,.012),(.18,.004),(.042,.005)):
  row=[]
  for j in range(N):
   t=j*2*pi/N;wr=r*(1+.075*cos(11*t)+.044*sin(3*t))
   u=a*wr*cos(t)*(1+.23*sin(t));v=b*wr*sin(t)
   row.append((x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z+zz+.012*r*sin(t)+.006*cos(11*t)*r))
  rings.append(row)
 return loft(f'Open pale shell valve {i+1}',rings,[3,3,3,3,4,4,4,3,3,3])
def build():
 global C,M
 C=bpy.data.collections.new(P+'East inlet | old storm shell-shingle lines');S.collection.children.link(C)
 for n,c,r in [('Shell-streak warm sand',(.50,.445,.317),.94),('Pale shell grit',(.554,.486,.354),.88),('Water-smoothed slate',(.207,.263,.274),.83),('Faded ivory shell',(.765,.714,.557),.82),('Pink sand shell lip',(.673,.502,.396),.77),('Buried sand',(.375,.324,.248),.94)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  pb=m.node_tree.nodes.get('Principled BSDF');pb.inputs['Base Color'].default_value=(*c,1);pb.inputs['Roughness'].default_value=r;M.append(m)
 for j in range(2):band(j)
 rng=random.Random(548);i=0
 for j in range(2):
  for k in range(15):
   t=.10+.80*k/14+rng.uniform(-.021,.021)
   x,y=center(j,t);x+=rng.uniform(-.55,.55)*rib(j,t)
   z=surface(x,y,j,t)
   pebble(i,x,y,z,rng.uniform(.062,.124),rng.uniform(.052,.090),[2,2,1,5,2][k%5],rng.random()*pi*2);i+=1
 for i,(j,t) in enumerate(((0,.15),(0,.38),(0,.62),(0,.82),(1,.22),(1,.48),(1,.71),(1,.88))):
  x,y=center(j,t);x+=(-1)**i*.46*rib(j,t);y+=.077
  z=surface(x,y,j,t+.077/(3.17-.28*j))
  shell(i,x,y,z+.005,.103+.019*(i%3),.086+.012*(i%2),rng.random()*pi*2)
def qa():
 ns=[o for o in S.objects if o.name.startswith(P)]
 assert len(ns)==40,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-10 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 N=bvh(ns,R)
 B=bvh([o for o in ns if 'Banked' in o.name],R)
 g=0
 for j in (0,1):
  for i in range(25):
   t=.105+i*.032;x,y=center(j,t)
   for u in (-.64,-.32,0,.32,.64):
    xx=x+u*rib(j,t);z=ground(xx,y)
    assert B((xx,y,z+.15),(0,0,-1),.15)
    assert B((xx,y,z-.11),(0,0,1),.11)
    assert not O((xx,y,z+.21),(0,0,-1),.275),(xx,y)
    g+=1
 g2=0
 for o in ns:
  if 'Banked' in o.name:continue
  c=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
  h=B((c.x,c.y,c.z+.20),(0,0,-1),.34)
  assert h and min(v.co.z for v in o.data.vertices)<h[0][2]<max(v.co.z for v in o.data.vertices),(o.name,h)
  g2+=1
 p=0
 for i in range(14):
  y=-124.50+i*.47
  for j in range(11):
   x=-41.80+j*.29
   assert not N((x,y,5.5),(0,0,-1),3.45),(x,y)
   p+=1
 return dict(stage='S548',closed_parts=len(ns),retained_terrain_seats=g,grounded_cobbles_and_shells=g2,unchanged_path_margin_samples=p,legacy_feature_exclusion_samples=g,retained_scene_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['retained_scene_digest']==h
if not verify:
 S['S548 East inlet shell-shingle lines']='Two former storm edges of shell-rich sand, slate pebbles and open shells, fitted to the existing slope away from the contour footpath.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
