"""S467 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S467 | '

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
from math import pi,cos,sin
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
C=None;M=[]
def material(n,rgb,rough=.7,metal=0):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def mesh(n,V,F,K,bev=0):
 m=bpy.data.meshes.new(P+n);m.from_pydata(V,[],F)
 for q in M:m.materials.append(q)
 for p,k in zip(m.polygons,K):p.material_index=k
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o)
 if bev:
  q=o.modifiers.new('Hand softened arris','BEVEL');q.width=bev;q.segments=3
  o.modifiers.new('Corner normals','WEIGHTED_NORMAL')
 return o
def block(n,x,y,z,k,bev=.002):
 V=[(i,j,l) for l in z for i,j in ((x[0],y[0]),(x[1],y[0]),(x[1],y[1]),(x[0],y[1]))]
 F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 return mesh(n,V,F,[k]*6,bev)
def contour(x,y,r,z,dx=0):
 return [(ix+r*cos((a+j/4)*pi/2),iy+r*sin((a+j/4)*pi/2),z+dx) for a,(ix,iy) in enumerate(((x[1]-r,y[1]-r),(x[0]+r,y[1]-r),(x[0]+r,y[0]+r),(x[1]-r,y[0]+r))) for j in range(5)]
def ringed(n,R,K):
 N=len(R[0]);F=[tuple(range(N-1,-1,-1))];I=[K[0]]
 for i in range(len(R)-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;F.append((a,b,b+N,a+N));I.append(K[i])
 F.append(tuple(range(N*(len(R)-1),N*len(R))));I.append(K[-1])
 return mesh(n,[v for L in R for v in L],F,I)
from math import tau,sqrt
Z=29.008
baskets=[(31.055,47.672,.272,.219),(31.065,48.190,.270,.218)]
def profile(c,x,y,a,p=.50):
 from math import copysign
 return Vector((c[0]+x*copysign(abs(cos(a))**p,cos(a)),c[1]+y*copysign(abs(sin(a))**p,sin(a)),0))
def tubes(n,ps,radii,ks,cyclic=True,N=8):
 T=[];F=[];K=[]
 for j,q in enumerate(ps):
  a=(ps[(j+1)%len(ps)]-ps[j-1]) if cyclic else (ps[min(j+1,len(ps)-1)]-ps[max(0,j-1)])
  a.normalize();b=a.cross(Vector((0,0,1)))
  if b.length<.15:b=a.cross(Vector((0,1,0)))
  b.normalize();c=a.cross(b)
  T.append([q+b*(radii[j]*cos(tau*i/N))+c*(radii[j]*sin(tau*i/N)) for i in range(N)])
 if not cyclic:F.append(tuple(range(N-1,-1,-1)));K.append(ks[0])
 for j in range(len(ps)-(0 if cyclic else 1)):
  a=j*N;b=(j+1)%len(ps)*N
  for i in range(N):
   v=(i+1)%N;F.append((a+i,a+v,b+v,b+i));K.append(ks[j])
 if not cyclic:
  a=(len(ps)-1)*N;F.append(tuple(a+i for i in range(N)));K.append(ks[-1])
 return mesh(n,[v for R in T for v in R],F,K)
def build():
 global C,M
 C=bpy.data.collections.new(P+'S261 receiving counter | paired low wicker return baskets');S.collection.children.link(C)
 M=[material('Basket base waxed ash',(.316,.17,.077)),material('Split willow ochre',(.493,.301,.123)),material('Honey willow',(.620,.388,.160)),material('Shaded soaked willow',(.363,.193,.062)),material('Deep sea-green weave',(.077,.277,.232)),material('Lighter verdigris weave',(.163,.386,.310)),material('Chestnut oiled grips',(.29,.140,.052))]
 for i,(x,y,rx,ry) in enumerate(baskets):
  n=('Empty jar return' if i==0 else 'Small tray return')+' | '
  c=(x,y);N=176
  rings=[]
  for z,scale in ((Z+.022,.87),(Z+.027,.90),(Z+.045,.92),(Z+.051,.92)):
   rings.append([profile(c,rx*scale,ry*scale,tau*j/N)+Vector((0,0,z)) for j in range(N)])
  ringed(n+'fitted sealed ash floor',rings,[0]*4)
  for k in (-1,1):
   block(n+'stone-floor bearing runner '+str(k),(x+k*.127-.028,x+k*.127+.028),(y-.168,y+.168),(Z-.001,Z+.028),0,.003)
  for j in range(22):
   a=tau*j/22;ps=[]
   for t in (0,.18,.45,.77,1):
    q=profile(c,rx*(.907+.093*t),ry*(.907+.093*t),a)
    q.z=Z+.041+.219*t;ps.append(q)
   tubes(n+'split willow vertical stake %02d'%j,ps,[.0068,.007,.007,.0067,.006],[(3 if j%3 else 1)]*5,False)
  for j in range(15):
   t=j/14;p=[]
   for k in range(N):
    a=tau*k/N;r=.917+.085*t+.016*cos(22*a+j*3.14159);q=profile(c,rx*r,ry*r,a)
    q.z=Z+.052+.203*t+.0016*sin(44*a+j);p.append(q)
   if j in (5,6,7):k=4 if j!=6 else 5
   else:k=(1,2,1,3)[(j+i)%4]
   tubes(n+'under-over weave course %02d'%j,p,[.0085]*N,[k]*N)
  for j in range(2):
   ps=[]
   for k in range(N):
    q=profile(c,rx*(1.006+.009*sin(22*tau*k/N+j*3.14159)),ry*(1.006+.009*sin(22*tau*k/N+j*3.14159)),tau*k/N)
    q.z=Z+.259+.011*j;ps.append(q)
   tubes(n+'bound rolled lip '+str(j),ps,[.011]*N,[2 if j else 3]*N)
  for s in (-1,1):
   ps=[]
   for k in range(41):
    t=k/40;p=Vector((x+.122*(2*t-1),y+s*(ry*.96+.012*sin(t*3.14159)),Z+.237+.088*sin(t*3.14159)))
    ps.append(p)
   tubes(n+'arched solid hand bow '+str(s),ps,[.012]*len(ps),[6]*len(ps),False,10)
def qa():
 obj=[o for o in S.objects if o.name.startswith(P)];assert len(obj)==88,len(obj)
 R=((30.5,31.6),(47.38,48.55),(28.95,29.53))
 G=bvh([o for o in S.objects if o.name.startswith(('S89 |','S261 |'))],R);N=bvh(obj,R)
 bear=0;floor=0;free=0;sweep=0
 for o in obj:
  d=bmesh.new();d.from_mesh(o.data);assert all(e.is_manifold for e in d.edges) and d.calc_volume(signed=True)>1e-8,o.name;d.free()
  for v in o.data.vertices:
   x,y,z=v.co
   assert 30.74<x<31.36 and 47.43<y<48.43 and 29.005<z<29.35,(o.name,tuple(v.co))
 for x,y,rx,ry in baskets:
  for s in (-1,1):
   for i in range(13):
    k=y-.153+i*.0255;j=x+s*.127
    h=G((j,k,29.10),(0,0,-1),.16);q=N((j,k,28.96),(0,0,1),.075)
    assert h and abs(h[0][2]-Z)<.001 and q and q[0][2]<Z,(h,q)
    bear+=1
  for j in range(8):
   for k in range(12):
    p=x-.082+.023*j;y0=y-.110+.020*k
    h=N((p,y0,29.41),(0,0,-1),.41)
    assert h and 'sealed ash floor' in h[1] and Z+.045<h[0][2]<Z+.054,h
    floor+=1
  for j in range(11):
   for k in range(13):
    u=x-.23+j*.046;v=y-.194+k*.032
    h=G((u,v,29.41),(0,0,-1),.50)
    assert h and abs(h[0][2]-Z)<.002,h
    free+=1
 for i in range(30):
  k=47.43+i*.034
  for u in (30.31,30.39,30.47,30.56,30.65):
   assert not N((u,k,29.40),(0,0,-1),.5);sweep+=1
 return dict(stage='S467',hand_woven_baskets=2,closed_meshes=len(obj),floor_bearing_probes=bear,clear_basket_interiors=floor,free_cradle_space=free,unobstructed_passage_probes=sweep,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S467 Pair of wicker return baskets']='Two low baskets below the S261 staging cradle keep empties and small trays apart while preserving the stone counter, aisle and original dry rack.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
