"""S507 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S507 | '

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
from math import sin,cos,pi
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((77.95,83.55),(26.76,28.55),(28.60,32.32))
old=[o for o in S.objects if not o.name.startswith(P)]
roof=bvh([o for o in old if o.name.startswith('S475 |') and 'open hemmed' in o.name],R)
pier=bvh([o for o in old if o.name.startswith('S180 | Pier 1-') and 'full carved limestone' in o.name],R)
ground=bvh([o for o in old if o.name.startswith(('V010 | headland','S180 | Continuous ashlar court'))],R)
A=[]
for side,k in [('West',-1),('East',1)]:
 x=78.315 if k<0 else 83.165
 X=x-.10*k
 D=[(x,27.467,31.844,.209),(x,27.467,31.831,.213),(x,27.465,31.795,.184),(x,27.457,31.692,.126),
  (x,27.474,31.567,.081),(x-.018*k,27.535,31.475,.078),(X+.013*k,27.665,31.371,.077),(X,27.673,31.243,.077),
  (X,27.673,30.328,.077),(X,27.673,29.424,.077),(X,27.662,29.291,.077),(X,27.596,29.181,.077),
  (X,27.483,29.128,.082),(X,27.427,29.096,.091)]
 A.append((side,k,x,X,D))
def section(D,i):
 center=Vector(D[i][:3]);t=(Vector(D[min(i+1,len(D)-1)][:3])-Vector(D[max(0,i-1)][:3])).normalized()
 u=Vector((1,0,0));u=(u-u.dot(t)*t).normalized();v=t.cross(u)
 return center,t,u,v
def build():
 C=bpy.data.collections.new(P+'Covered east court | rain drops and splashstones');S.collection.children.link(C);M=[]
 for n,c,r,mt in [('Verdigris copper',(.202,.365,.299),.55,.59),('Pale raw copper hem',(.502,.285,.133),.43,.61),('Dark patina inside',(.162,.242,.199),.62,.49),('Chased bronze collars',(.380,.237,.124),.47,.65),('Shellstone channel',(.492,.460,.372),.88,0),('Dark wet lime channel',(.319,.347,.322),.88,0),('Soft salt wear edge',(.577,.52,.42),.87,0)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;s.inputs['Metallic'].default_value=mt;M.append(m)
 def mesh(n,Q):
  V,F,K=Q;n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();o=bpy.data.objects.new(n,m);C.objects.link(o)
 def shell(Q,D,h,N=40,mat=0):
  V,F,K=Q;n=len(V);L=len(D)
  for d in (0,-h):
   for i,(x,y,z,r) in enumerate(D):
    c,t,u,v=section(D,i)
    for j in range(N):
     a=2*pi*j/N;rho=(r+d)*(1+.006*sin(6*a+1.2));V.append(tuple(c+rho*(u*cos(a)+v*sin(a))))
  gap=L*N
  for g in (0,gap):
   for i in range(L-1):
    for j in range(N):
     a=n+g+i*N+j;b=n+g+i*N+(j+1)%N
     F.append((a,b,b+N,a+N));K.append((1 if mat==0 and i==0 else mat) if not g else 2)
  for i in (0,L-1):
   for j in range(N):
    a=n+i*N+j;b=n+i*N+(j+1)%N
    F.append((a,b,b+gap,a+gap));K.append(1)
 def link(Q,points,rs,k=3,N=14):
  V,F,K=Q;n=len(V);S=[(*p,r) for p,r in zip(points,rs)]
  for l,r in enumerate(rs):
   c,t,u,v=section(S,l)
   if abs(Vector((1,0,0)).dot(t))>.997:
    u=Vector((0,1,0));v=t.cross(u)
   for j in range(N):
    a=2*pi*j/N;V.append(tuple(c+r*(u*cos(a)+v*sin(a))))
  F.append(tuple(n+j for j in range(N)));K.append(k)
  for i in range(len(rs)-1):
   for j in range(N):
    a=n+i*N+j;b=n+i*N+(j+1)%N;F.append((a,b,b+N,a+N));K.append(k)
  F.append(tuple(n+N*(len(rs)-1)+j for j in range(N)));K.append(k)
 def piece(Q,d,m):
  V,F,K=Q;n=len(V);V.extend(d);F.extend(tuple(n+j for j in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);K.extend([m,m,6 if m==4 else m,m,m,m])
 for side,k,x,X,D in A:
  P0=[[],[],[]];shell(P0,D,.011);mesh(side+' open copper inlet and bent drop',P0)
  Q=[[],[],[]]
  for z in (31.106,30.313,29.55):
   shell(Q,[(X,27.673,z+.038,.096),(X,27.673,z+.028,.109),(X,27.673,z-.031,.106),(X,27.673,z-.041,.091)],.023,40,3)
   q=pier((X,28.230,z),(float(-k),0,0),.83);assert q,(side,z)
   seat=q[0][0]-.029*k
   for dy in (-.030,.030):
    link(Q,[(X-.081*k,27.701+dy,z),(X-.146*k,27.759+dy,z+.018),
           (X+(seat-X)*.69,28.083+dy,z+.006),(seat,28.23+dy,z)],[.023,.027,.031,.038])
  mesh(side+' chased collar and three pier stays',Q)
  V=[[],[],[]]
  # The floor of this open stone channel drops to an unobstructed south lip, outside the walking zone.
  lo,hi=26.99,27.803
  def zz(y):return 28.805+.092*((y-lo)/(hi-lo))
  piece(V,[(X+u,y,z) for z0 in (0,1) for u,y in [(-.232,lo),(.232,lo),(.221,hi),(-.221,hi)] for z in [(zz(y) if z0 else 28.745)]],5)
  for b in (-1,1):
   a=X+b*.169;B=X+b*.25
   piece(V,[(u,y,z) for q in (0,1) for u,y in [(min(a,B),lo+.041),(max(a,B),lo+.041),(max(a,B),hi),(min(a,B),hi)] for z in [(zz(y)+.069 if q else zz(y)-.019)]],4)
  piece(V,[(X+u,y,z) for zz0 in (0,1) for u,y in [(-.217,hi-.074),(.217,hi-.074),(.205,hi),(-.205,hi)] for z in [(zz(y)+.082 if zz0 else zz(y)-.015)]],4)
  mesh(side+' south-open runoff shoe',V)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==6
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  assert all(78.08<v.co.x<83.45 and 26.977<v.co.y<28.31 and 28.734<v.co.z<31.857 for v in o.data.vertices),o.name
 H=bvh(obs,R)
 intake=lumen=walljoin=seat=openout=route=0
 for side,k,x,X,D in A:
  pipe=bvh([o for o in obs if side in o.name and 'open copper' in o.name],R)
  stone=bvh([o for o in obs if side in o.name and 'runoff shoe' in o.name],R)
  for i in range(17):
   x0=x-.060+i*.0075
   q=roof((x0,27.527,32.08),(0,0,-1),.315)
   assert q and 31.847<q[0][2]<31.93,(side,x0,q)
   assert not pipe((x0,27.527,31.866),(0,0,-1),.047),(side,x0)
   intake+=1
  for i in range(1,len(D)-1):
   c,t,u,v=section(D,i);c=c.lerp(Vector(D[i+1][:3]),.29);r=D[i][3]
   for j in range(18):
    a=2*pi*(j+.337)/18;d=u*cos(a)+v*sin(a);q=pipe(c,d,r+.055);assert q,(side,i,j)
    assert .047<(Vector(q[0])-c).length<r+.022,(side,i,j,q);lumen+=1
  for z in (31.106,30.313,29.55):
   for dy in (-.025,.025):
    p=pier((X,28.23+dy,z),(-float(k),0,0),.83)
    h=H((X-.86*k,28.23+dy,z),(float(k),0,0),.49)
    assert h and p and .002<(-k)*(h[0][0]-p[0][0])<.072,(side,z,dy,p,h);walljoin+=1
  for i in range(16):
   for j in range(15):
    x0=X-.151+i*.0201;y=27.10+j*.042
    q=ground((x0,y,29.12),(0,0,-1),.45)
    r=stone((x0,y,28.715),(0,0,1),.09)
    assert q and r and r[0][2]<q[0][2],(side,x0,y,q,r);seat+=1
  for i in range(10):
   x0=X-.107+i*.023
   assert not stone((x0,27.18,28.839),(0,-1,0),.213),(side,x0)
   openout+=1
 for u,v in [(79.43,82.04),(83.44,83.54)]:
  for i in range(32):
   x0=u+(v-u)*i/31
   for j in range(29):
    y=26.993+j*.052
    assert not H((x0,y,32.1),(0,0,-1),3.36),(x0,y);route+=1
 return dict(stage='S507',copper_rain_drops=2,open_stone_runoff_shoes=2,old_gutter_overlap_probes=intake,lumen_samples=lumen,pier_mount_probes=walljoin,stone_bedding_probes=seat,unblocked_south_mouth_probes=openout,protected_routes_probes=route,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S507 East court rain drops']='Paired hollow copper drops beneath S475 gutter low ends, with pier-mounted bronze stays and south-open shellstone runoff shoes outside the original approach.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
