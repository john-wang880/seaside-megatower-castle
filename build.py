"""S466 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S466 | '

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
from math import sin,cos,sqrt,tau
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
C=None;M=[]
def material(n,rgb,rough=.9):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
 return m
def closed(n,T,A,K,cap=True,smooth=False):
 N=len(T[0]);F=[];I=[]
 if cap:F.append(tuple(range(N-1,-1,-1)));I.append(K[0])
 for j in range(len(T)-(1 if cap else 0)):
  k=(j+1)%len(T)
  for i in range(N):F.append((j*N+i,j*N+(i+1)%N,k*N+(i+1)%N,k*N+i));I.append(K[j] if isinstance(K[j],int) else K[j][i])
 if cap:F.append(tuple(range((len(T)-1)*N,len(T)*N)));I.append(K[-1])
 m=bpy.data.meshes.new(P+n);m.from_pydata([v for L in T for v in L],[],F)
 for q in M:m.materials.append(q)
 for p,k in zip(m.polygons,I):p.material_index=k;p.use_smooth=smooth and len(p.vertices)==4
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o);return o
def frame(v):
 a=Vector(v).normalized();u=a.cross(Vector((0,0,1)))
 if u.length<.25:u=a.cross(Vector((0,1,0)))
 u.normalize();return u,a.cross(u).normalized()
def ring(pt,u,v,rx,ry,N,seed=0):
 q=Vector(pt);return [q+(u*(rx*cos(a))+v*(ry*sin(a)))*(1+.063*sin(5*a+seed)+.036*cos(9*a+.81*seed)) for i in range(N) for a in (tau*i/N,)]
def root(n,pts,r,seed):
 rr=[]
 for i,q in enumerate(pts):
  u,v=frame(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)]) )
  rr.append(ring(q,u,v,r[i],r[i]*.89,10,seed+.12*i))
 return closed(n,rr,None,[1 if i%3 else 0 for i in range(len(pts))],True,True)
R=((-246,-237),(-119,-104),(13.8,18.4))
old=[o for o in S.objects if not o.name.startswith(P)]
V0=[o for o in old if o.name.startswith('V002 | western')]
water=[o for o in old if o.name.startswith('S206 |') and 'water snapshot' in o.name]
G=bvh(V0,R);W=bvh(water,R)
def ground(x,y):q=G((x,y,18),(0,0,-1),4.4);assert q,(x,y);return q[0][2]
def linear(A,t):
 i=min(len(A)-2,int(t));d=t-i
 return tuple((1-d)*x+d*y for x,y in zip(A[i],A[i+1]))
D=(
 ((-240.87,-116.83,.281),(-240.65,-116.21,.248),(-240.55,-115.48,.223),(-240.62,-114.79,.208),(-240.73,-114.13,.188),(-240.69,-113.48,.173)),
 ((-239.66,-111.97,.223),(-239.51,-111.52,.209),(-239.49,-110.99,.185),(-239.51,-110.55,.161),(-239.54,-109.95,.132),(-239.53,-109.52,.116))
)
def axis(Q,t):
 x,y,r=linear(Q,t);z=ground(x,y)+.82*r+.004*sin(t*1.8);return Vector((x,y,z)),r
def moss(n,pt,rx,ry,z,k,seed):
 q=Vector(pt);rs=[]
 for l,f in ((-.75,.65),(-.31,.94),(.26,1),(.75,.81),(.99,.45)):
  u,v=Vector((1,0,0)),Vector((0,1,0));rs.append(ring(q+Vector((0,0,l*z)),u,v,rx*f,ry*f,14,seed))
 return closed(n,rs,None,[k]*5,True,True)
def build():
 global C,M
 C=bpy.data.collections.new(P+'South runoff hollows | alder deadwood refuges');S.collection.children.link(C)
 M=[material('Rain-dark fissured alder bark',(.117,.072,.042)),material('Aged warm bark plates',(.248,.144,.072)),material('Exposed alder endgrain',(.499,.295,.140)),material('Hollow rotten alder interior',(.174,.098,.041)),material('Bank moss shade',(.146,.236,.079)),material('Pale moss tips',(.298,.370,.113)),material('Silvery bark surface',(.319,.279,.202))]
 for i,Q in enumerate(D):
  u=Random(2943+i)
  pts=[];rad=[]
  for j in range(19):
   p,r=axis(Q,5*j/18);pts.append(p);rad.append(r)
  rings=[];K=[]
  for j,(q,r) in enumerate(zip(pts,rad)):
   a,b=frame(pts[min(j+1,18)]-pts[max(j-1,0)])
   rs=ring(q,a,b,r,r*.94,30,.9+j*.072)
   if j==18:
    d=(pts[j]-pts[j-1]).normalized()
    for k,v in enumerate(rs):v+=d*(.022*sin(k*1.13)+.013*sin(k*2.74))
   rings.append(rs);K.append([6 if (k*7+j//4)%23<2 else (1 if (k*13+j//2)%7<3 else 0) for k in range(30)])
  q,r=pts[-1],rad[-1];a,b=frame(pts[-1]-pts[-2]);d=(pts[-1]-pts[-2]).normalized()
  # Broken rim steps into a genuinely empty concave pocket ending in dark punkwood.
  for depth,f,k in ((.014,.81,2),(.038,.60,2),(.136,.51,3),(.26,.38,3),(.298,.18,3)):
   rings.append(ring(q-depth*d,a,b,r*f,.94*r*f,30,2.16));K.append([k]*30)
  K[18]=[2]*30
  K[0]=0;K[-1]=3
  closed('Settled alder %d with broken hollow end'%(i+1),rings,None,K,True,True)
  for j,(t,sign,dx,dy) in enumerate(((.27,-1,.29,.51),(.63,1,.38,.42),(1.47,-1,.32,.56),(2.05,1,.29,.49),(3.23,-1,.26,.45),(3.74,1,.36,.35),(4.21,-1,.26,.41))):
   p,r=axis(Q,t); s=Vector((p.x+sign*dx,p.y+dy*(1 if j%3 else -1),0));s.z=ground(s.x,s.y)-.019
   pp=Vector((p.x+sign*r*.68,p.y+.10*(1 if j%3 else -1),p.z+.07))
   qq=(p+s)*.5;qq.z=ground(qq.x,qq.y)+.128+(j%2)*.032
   root('Alder %d splayed snapped limb %d'%(i+1,j+1),[p+Vector((0,0,r*.25)),pp,qq,s],[.078-i*.014,.065-i*.011,.039,.017],u.random()*2)
  for j in range(19 if i==0 else 14):
   pieces=((.22,1.38),(2.13,2.84),(3.53,4.64)) if i==0 else ((.18,1.38),(2.03,2.46),(3.49,4.31))
   a,b=pieces[(j*3)//(19 if i==0 else 14)];t=u.uniform(a,b)
   q,r=axis(Q,t);dx=u.uniform(-.63,.63)*r;q.x+=dx;q.z+=sqrt(r*r-dx*dx)*.92
   moss('Alder %d moss pad %02d'%(i+1,j+1),q,u.uniform(.043,.119),u.uniform(.053,.153),u.uniform(.010,.034),4+int(j%4==3),j*.53)
def qa():
 obj=[o for o in S.objects if o.name.startswith(P)];assert len(obj)==49
 v=bvh(obj,R);pools=0;contacts=0;gaps=0
 for o in obj:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1e-6,o.name;b.free()
  for w in o.data.vertices:
   x,y,z=w.co
   assert -241.6<x<-238.9 and -117.22<y<-109.1 and 13.95<z<17.3,(o.name,tuple(w.co))
 for row in D:
  for i in range(36):
   q,r=axis(row,5*(i+.55)/36)
   z=ground(q.x,q.y);t=v(q+Vector((0,0,.55)),(0,0,-1),.71)
   w=v((q.x,q.y,z-.16),(0,0,1),.23)
   if w and w[0][2]<z+.032:contacts+=1
   assert t and t[0][2]>z+.09,(q,t)
 for i in range(86):
  y=-117.75+i*.15
  for j in range(37):
   x=-244.05+j*.12
   q=W((x,y,18),(0,0,-1),4)
   if q:assert not v((x,y,18),(0,0,-1),4);pools+=1
 for i in range(36):
  y=-117.3+i*.23
  for x in (-238.84,-238.52,-238.27):
   assert not v((x,y,18),(0,0,-1),4);gaps+=1
 assert contacts>50 and pools>200,(contacts,pools)
 return dict(stage='S466',hollow_downed_alder_logs=2,closed_meshes=len(obj),native_terrain_bearing_probes=contacts,unchanged_water_probes=pools,open_upper_bank_probes=gaps,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S466 Worn alder refuges']='Two bank-borne alder lengths beside S206 have angular roots, green moss and truly hollow broken ends; retreat space and open water are retained.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
