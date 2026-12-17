"""S447 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S447 | '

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
from random import Random
from math import sin,cos,tau,pi,hypot,sqrt
out=Path(sys.argv[sys.argv.index('--')+1]);verify=sys.argv[-1]=='verify'
R=((-128,-88),(-95,-61),(11,30));E=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in E if o.name.startswith('V002 | western headland')],R)
O=bvh([o for o in E if o.name.startswith(('S226 |','S104 | exact retained','Loose limestone','V008 |','S113 |'))],R)
patches=[(-121.05,-70.18,4.3,2.10,.41),(-111.7,-85.35,5.3,2.01,-.13),(-98.3,-69.05,4.45,2.11,-.46)]
def ground(x,y):
 q=G((x,y,29),(0,0,-1),18);assert q,(x,y);return q[0][2]
def xy(i,u,v):
 x,y,a,b,t=patches[i];U=a*u;V=b*(v+.18*sin(2.9*u+i*.6))
 return x+U*cos(t)-V*sin(t),y+U*sin(t)+V*cos(t)
def clear(x,y,z,r=.14):
 for dx,dy in ((0,0),(r,0),(-r,0),(0,r),(0,-r)):
  q=O((x+dx,y+dy,z+1.05),(0,0,-1),1.12)
  if q:return False
 return True
def roots(i):
 rg=Random(447818+i);P0=[]
 for ix in range(35):
  for iy in range(14):
   u=-.94+1.88*(ix+rg.random())/35;v=-.92+1.84*(iy+rg.random())/14
   edge=1+.11*cos(u*7.5+i)-.12*sin(v*6.1+i)
   if u*u+v*v>edge or (sin(10*u+3*v+i)*cos(3*u-8*v)+rg.uniform(-.59,.59)<-.68):continue
   x,y=xy(i,u,v);z=ground(x,y)
   if clear(x,y,z):P0.append((x,y,z,u,v))
 return P0
def build():
 C=bpy.data.collections.new(P+'Copper oak glade | Three bluebell and fern drifts');S.collection.children.link(C)
 pal=(('Fern central rib',(.227,.340,.107)),('Glossy bluebell blade',(.153,.273,.147)),('Spring fern green',(.340,.473,.161)),('Fern shadow',(.199,.316,.109)),('Fern lime tips',(.459,.554,.220)),('Deep violet flower throat',(.190,.225,.440)),('Cobalt blue violet petal',(.232,.290,.638)),('Lilac folded lip',(.431,.400,.719)),('Cool periwinkle blue',(.307,.414,.683)),('Weathered bronze fern',(.427,.375,.145)))
 M=[]
 for n,k in pal:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*k,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*k,1);M.append(m)
 def save(n,A):
  V,F,K=A;me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  obj=bpy.data.objects.new(P+n,me);C.objects.link(obj)
 def loft(A,rings,ks):
  V,F,K=A;N=len(rings[0]);c=len(V);V.extend(tuple(p) for R0 in rings for p in R0);F.append(tuple(range(c,c+N)));K.append(ks[0])
  for j in range(len(rings)-1):
   for k in range(N):
    a=c+j*N+k;b=c+j*N+(k+1)%N;F.append((a,b,b+N,a+N));K.append(ks[j])
  c+=N*(len(rings)-1);F.append(tuple(range(c,c+N)));K.append(ks[-1])
 def stem(A,P0,rs,key,shape=0):
  rr=[]
  for j,(p,r) in enumerate(zip(P0,rs)):
   T=(P0[min(j+1,len(P0)-1)]-P0[max(j-1,0)]).normalized();U=T.cross(Vector((.4,.8,.037))).normalized();V=T.cross(U)
   rr.append([p+r*(cos(tau*k/6)*U+sin(tau*k/6)*(shape or 1)*V) for k in range(6)])
  loft(A,rr,[key]*len(P0))
 def blade(A,o,a,d,h,w,k):
  U=Vector((cos(a),sin(a),0));L=Vector((-sin(a),cos(a),0));Z=Vector((0,0,1));r=[]
  for j in range(6):
   t=j/5;t0=max(.043,sin(pi*t)**.72);p=o+U*(d*t)+Z*(h*(1.67*t-.67*t*t)+.037*sin(t*pi))
   r.append([p+L*w*t0*cos(k*tau/6)+Z*w*.16*t0*sin(k*tau/6) for k in range(6)])
  loft(A,r,[k]*6)
 def bell(A,p,a,h,r,k):
  U=Vector((cos(a),sin(a),0));L=Vector((-sin(a),cos(a),0));Z=Vector((0,0,1));rr=[]
  # Outer wall curls at its lip then returns to a recessed, closed inner throat.
  for j,(d,w) in enumerate(((0,.32),(.31,.64),(.69,.76),(1,1),(.985,.78),(.42,.43),(.27,.18))):
   C0=p+U*(d*.024)-Z*(h*d)
   rr.append([C0+r*w*(1+.15*cos(tau*m/2))* (U*cos(tau*m/10)+L*sin(tau*m/10))+Z*(h*.10*cos(tau*m/2) if j in (3,4) else 0) for m in range(10)])
  loft(A,rr,[k,k,k,7,5,5,5])
 for i in range(3):
  Q=roots(i)
  for group in range(3):
   A=([],[],[]);B=([],[],[]);rg=Random(44729+i*11+group)
   for j,(x,y,z,u,v) in enumerate(Q):
    if j%3!=group:continue
    o=Vector((x,y,z-.064))
    if (j+2*i)%6==0:
     for a0 in range(6):
      a=a0*2.399963+rg.uniform(-.28,.28);d=rg.uniform(.23,.47);h=rg.uniform(.22,.44)
      U=Vector((cos(a),sin(a),0));Z=Vector((0,0,1));N=9
      pp=[o+U*d*(q/(N-1))**1.3+Z*h*sin(q/(N-1)*1.83) for q in range(N)]
      stem(A,pp,[.012*(1-q/(N-1))+.002 for q in range(N)],0)
      for e in range(1,8):
       l=.136*(sin(pi*e/9)**.79); w=l*.28
       for sign in (-1,1):blade(A,pp[e],a+sign*(.99+e*.037),l,.016,w,(2,3,4,2,9)[(a0+i+e)%5])
    else:
     for l in range(3):blade(A,o,l*2.399963+rg.random(),rg.uniform(.10,.23),rg.uniform(.17,.31),rg.uniform(.013,.026),1)
     a=rg.uniform(0,tau);h=rg.uniform(.29,.55);U=Vector((cos(a),sin(a),0));Z=Vector((0,0,1))
     pp=[o+Z*h*t+U*(.105*t**2.65) for t in [0,.21,.42,.62,.8,1]]
     stem(B,pp,[.009,.008,.007,.005,.004,.003],0)
     for e in range(1,5):
      p=pp[e+1];aa=a+(-1 if e%2 else 1)*(.20+e*.11);D=Vector((cos(aa),sin(aa),0));r=rg.uniform(.030,.046)*(1-e*.067)
      q=p+D*(.030+e*.009)+Z*.012
      stem(B,[p,p.lerp(q,.58)+Z*.012,q],[.005,.004,.003],0)
      bell(B,q,aa,rg.uniform(.056,.077),r,(6,8,6,7)[(j+e+i)%4])
   save(f'{i+1}.{group+1} | oak-floor fern and strap leaves',A)
   save(f'{i+1}.{group+1} | arched bluebell stems and recessed bells',B)
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==18
 T=bvh(V,R);survey=[];dry=0
 for ob in V:
  bm=bmesh.new();bm.from_mesh(ob.data);assert len(bm.faces)>200 and all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-4,ob.name;bm.free()
 for i in range(3):
  Q=roots(i);assert len(Q)>160,(i,len(Q));anchored=0
  for x,y,z,u,v in Q[::7]:
   q=T((x,y,z-.13),(0,0,1),.13);assert q and abs(q[0][2]-(z-.064))<.025,(i,z,q);anchored+=1
  lo=min(z for x,y,z,u,v in Q);hi=max(z for x,y,z,u,v in Q)
  survey.append(dict(patch=i+1,root_positions=len(Q),reopened_anchorage_samples=anchored,elevation_span=round(hi-lo,5)))
 for x in range(-124,-94,2):
  for y in (-81.6,-80.8,-79.9,-79.0,-78.1,-77.3,-76.3,-75.4):
   q=T((x,y,29),(0,0,-1),18);assert not q,(x,y,q);dry+=1
 return dict(stage='S447',closed_botanical_groups=len(V),rooted_drift_surveys=survey,open_middle_glade_samples=dry,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
w=qa();assert w['old_mesh_digest']==d
if not verify:
 S['S447 copper oak glade floor']='Three low irregular, terrain-rooted bluebell and fern drifts frame the existing mature copper oaks; the open middle, existing stems, terrain and access are left unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(w,indent=2)+'\n')
