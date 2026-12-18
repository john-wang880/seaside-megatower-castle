"""S464 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S464 | '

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
from math import sin,cos,pi,tau,sqrt
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
M=[];C=None
def mat(n,c,r=.85):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
 return m
def obj(n,V,F,K,smooth=False):
 m=bpy.data.meshes.new(P+n);m.from_pydata(V,[],F)
 for a in M:m.materials.append(a)
 for p,k in zip(m.polygons,K):p.material_index=k;p.use_smooth=smooth
 z=bmesh.new();z.from_mesh(m);bmesh.ops.recalc_face_normals(z,faces=list(z.faces));z.to_mesh(m);z.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o);return o
class Batch:
 def __init__(self):self.V=[];self.F=[];self.K=[]
 def sweep(self,V,k):
  N=len(V[0]);i0=len(self.V)
  self.V.extend(v for L in V for v in L)
  self.F.append(tuple(i0+i for i in range(N-1,-1,-1)));self.K.append(k)
  for i in range(len(V)-1):
   for j in range(N):
    a=i0+i*N+j;b=i0+i*N+(j+1)%N;self.F.append((a,b,b+N,a+N));self.K.append(k)
  r=i0+N*(len(V)-1);self.F.append(tuple(r+i for i in range(N)));self.K.append(k)
 def shaft(self,points,r,k,N=6):
  a=Vector(points[-1])-Vector(points[0]);a.normalize();u=a.cross(Vector((0,1,0))).normalized();v=a.cross(u)
  self.sweep([[Vector(p)+d*(u*cos(tau*i/N)+v*sin(tau*i/N)) for i in range(N)] for p,d in zip(points,r)],k)
 def ell(self,x,y,z,a,b,c,k,theta=0,N=8):
  self.sweep([[(x+a*f*cos(tau*j/N)*cos(theta)-b*f*sin(tau*j/N)*sin(theta),
                y+a*f*cos(tau*j/N)*sin(theta)+b*f*sin(tau*j/N)*cos(theta),z+h*c) for j in range(N)]
                for h,f in ((-.96,.17),(-.59,.8),(0,1),(.59,.8),(.96,.17))],k)
 def leaf(self,x,y,z,L,w,a):
  u=(cos(a),sin(a));v=(-u[1],u[0]);V=[]
  for t,d,h in ((0,.19,-.005),(.27,1,.060),(.58,.66,.086),(.98,.1,.103)):
   q=x+L*t*u[0];r=y+L*t*u[1];V.append([(q+w*d*cos(tau*i/6)*v[0],r+w*d*cos(tau*i/6)*v[1],z+h+.0035*sin(tau*i/6)) for i in range(6)])
  self.sweep(V,1 if L>.21 else 0)
R=((-247,-226),(-71,-60),(17,25))
old=[o for o in S.objects if not o.name.startswith(P)]
host=[o for o in old if o.name.startswith(('V002 | western','S278 |','S185 |','S357 |'))]
G=bvh(host,R)
def land(x,y):return G((x,y,25),(0,0,-1),9)
beds=((-243.35,-68.9,2.18,.86,.24),(-236.26,-64.9,2.26,.94,-.36),(-229.02,-68.35,1.93,.91,.28))
def layout():
 res=[]
 for i,(cx,cy,ax,ay,a) in enumerate(beds):
  u=Random(90171+i);Q=[]
  for tries in range(2000):
   theta=u.uniform(0,tau);f=sqrt(u.random());dx=ax*f*cos(theta);dy=ay*f*sin(theta)
   x=cx+dx*cos(a)-dy*sin(a);y=cy+dx*sin(a)+dy*cos(a)
   # Leave the existing stones and any woody stems entirely unobscured at their surface.
   if any((x-xx)**2+(y-yy)**2<.168**2 for xx,yy,*_ in Q):continue
   p=land(x,y)
   if not p or not p[1].startswith('V002 | western'):continue
   z=p[0][2]
   probes=[land(x+dx,y+dy) for dx,dy in ((.23,0),(-.23,0),(0,.23),(0,-.23))]
   if any(not t or not t[1].startswith('V002 | western') or abs(t[0][2]-z)>.17 for t in probes):continue
   Q.append((x,y,z,u.uniform(.76,1.29),u.randrange(4)))
   if len(Q)>=46:break
  assert len(Q)>=32,(i,len(Q));res.append(Q)
 return res
Q=layout()
def build():
 global C,M
 C=bpy.data.collections.new(P+'West salt garden | thrift drifts and silver rosettes');S.collection.children.link(C)
 M=[mat('Thrift windward dark blades',(.102,.217,.118)),mat('Upturned silvery thrift blades',(.283,.416,.227)),mat('Thrift slender bending scapes',(.202,.289,.139)),mat('Dry maroon outer calyces',(.278,.101,.099)),mat('Petal rose coral',(.724,.174,.255)),mat('Petal pale blush',(.848,.374,.418)),mat('Petal soft cream',(.875,.641,.499)),mat('Honey yellow centers',(.777,.511,.106))]
 for i,row in enumerate(Q):
  b=Batch();u=Random(47291+i)
  for j,(x,y,z,s,typ) in enumerate(row):
   b.ell(x,y,z+.011,.051*s,.045*s,.040*s,0)
   a=u.random()*tau
   for k in range(9):
    L=u.uniform(.105,.228)*s;w=u.uniform(.010,.018)*s
    b.leaf(x+u.uniform(-.02,.02),y+u.uniform(-.02,.02),z-.003,L,w,a+tau*k/9+u.uniform(-.32,.32))
   if typ==0:continue
   for k in range(2+int(typ==3)):
    a=u.random()*tau;r=u.uniform(.014,.064)*s
    ox=x+r*cos(a);oy=y+r*sin(a);h=u.uniform(.171,.302)*s
    sx=u.uniform(.018,.055)*s;sy=u.uniform(-.039,-.010)*s
    X,Y,Z=ox+sx,oy+sy,z+h
    b.shaft([(ox,oy,z-.020),(ox+sx*.23,oy+sy*.28,z+h*.48),(X,Y,Z)],[.008*s,.005*s,.0034*s],2)
    b.ell(X,Y,Z,.027*s,.026*s,.021*s,3)
    a=u.random()*tau
    for w in range(8):
     d=a+tau*w/8;lo=(.019 if w%2 else .028)*s
     b.ell(X+lo*cos(d),Y+lo*sin(d),Z+(.015 if w%2 else .010)*s,.018*s,.012*s,.010*s,4+(k+j+w)%3,d)
    b.ell(X,Y,Z+.021*s,.012*s,.011*s,.009*s,7)
  obj('Salt pocket %d | rooted rosettes and wind-leaning flower heads'%(i+1),b.V,b.F,b.K,True)
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==3
 N=bvh(V,R);open_probes=0;lay=0;anchors=0
 for i,(o,row) in enumerate(zip(sorted(V,key=lambda x:x.name),Q)):
  z=bmesh.new();z.from_mesh(o.data)
  assert all(e.is_manifold for e in z.edges) and z.calc_volume(signed=True)>0,o.name
  z.free()
  for x,y,h,s,typ in row:
   g=land(x,y);p=N((x,y,h+.65),(0,0,-1),.68);q=N((x,y,h-.12),(0,0,1),.14)
   assert g and g[1].startswith('V002 |') and p and h<=p[0][2]<h+.49 and q and q[0][2]<h,(p,q)
   anchors+=1;lay+=int(typ!=0)
 for i in range(44):
  x=-246.7+i*.452
  for y in (-70.55,-70.25,-66.93,-66.54,-62.11,-61.79,-61.39):
   if any((x-xx)**2+(y-yy)**2<.40**2 for row in Q for xx,yy,*_ in row):continue
   assert not N((x,y,25),(0,0,-1),9),(x,y)
   open_probes+=1
 assert anchors>=100 and lay>=65 and open_probes>200
 return dict(stage='S464',salt_garden_pockets=3,rooted_rosettes=anchors,flowering_plants=lay,dry_open_ground_probes=open_probes,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S464 Salt garden thrift']='Wind-leaning thrift rosettes trace three shallow pockets at the west garden bank, retaining stone exposures and unplanted gaps.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
