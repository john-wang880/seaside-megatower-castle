"""S452 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S452 | '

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
from math import sin,cos,pi,tau
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-100,-91),(-147,-129),(6,14))
old=[o for o in S.objects if not o.name.startswith(P)]
T=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
O=bvh([o for o in old if o.name.startswith(('S135 |','S222 |','S272 |','S284 |','S444 |','V008 | coastal rock'))],R)
def g(x,y):
 q=T((x,y,14),(0,0,-1),8);assert q,(x,y);return q[0][2]
def loc(t,u):
 x=-96.11-.26*t+.44*sin(1.72*pi*t);y=-132.70-11.0*t
 w=(.39+.36*sin(pi*t)**.59+.24*t)*(.82+.18*cos(3*pi*t))
 return x+u*w,y+.125*u*sin(tau*t)
def bed(t,u):
 a=sin(pi*t)**.42
 return -.042+a*(.101*(1-abs(u)**2)+.161*sin(pi*abs(u))**2)*(1+.115*sin(32*t-2*u))
def build():
 C=bpy.data.collections.new(P+'South bracken edge | fine stormwash runnel');S.collection.children.link(C)
 pal=(('Storm-sorted muted grit',(.352,.328,.263)),('Damp grey ochre center',(.289,.326,.312)),('Pale silt rib',(.462,.432,.343)),('Old slate gravel',(.333,.370,.346)),('Blue oblate shingle',(.278,.330,.336)),('Limonite stain on rounded stone',(.431,.337,.233)),('Silica fleck',(.548,.510,.414)))
 M=[]
 for n,c in pal:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.88;M.append(m)
 def add(n,V,F,K):
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 A,B=111,36;J=B+1;N=(A+1)*J;V=[];F=[];K=[];r=Random(45129)
 for layer in (0,1):
  for i in range(A+1):
   t=i/A
   for j in range(B+1):
    u=2*j/B-1;x,y=loc(t,u);z=g(x,y)+(bed(t,u) if layer else -.228)
    V.append((x,y,z))
 for i in range(A):
  for j in range(B):
   a=i*J+j;b=a+J;u=2*(j+.5)/B-1;t=(i+.5)/A
   stain=r.random();k=1 if abs(u)<.33+.09*sin(31*t) else 2 if abs(u)>.56 and sin(25*t+3*u)>.47 else 0
   k=k if stain>.09 else 3 if stain>.017 else 6
   F.extend(((a,a+1,b+1,b),(N+a,N+b,N+b+1),(N+a,N+b+1,N+a+1)));K.extend((0,k,k))
 L=list(range(J))+[i*J+B for i in range(1,A+1)]+[A*J+j for j in range(B-1,-1,-1)]+[i*J for i in range(A-1,0,-1)]
 for a,b in zip(L,L[1:]+L[:1]):F.append((a,b,b+N,a+N));K.append(0)
 add('Downslope storm grit and paired low silt banks',V,F,K)
 for j in range(6):
  V=[];F=[];K=[];rg=Random(45281+j*11);side=(-1,1)[j%2]
  for i in range(27):
   t=.10+(j//2)*.272+rg.uniform(.010,.189);sign=side
   u=sign*rg.uniform(.53,.87);x,y=loc(t,u)
   Z=g(x,y)+bed(t,u);a=rg.uniform(.039,.123);b=rg.uniform(.045,.164);h=rg.uniform(.027,.075);theta=rg.uniform(0,tau);sig=rg.uniform(0,tau);q=len(V);n=8
   for s,rise in ((.73,-.054),(1,.011),(.70,h)):
    for k in range(n):
     p=tau*k/n;radius=s*(1+.12*sin(p*3+sig)+.06*cos(p*5))
     X=x+radius*(a*cos(p)*cos(theta)-b*sin(p)*sin(theta))
     Y=y+radius*(a*cos(p)*sin(theta)+b*sin(p)*cos(theta))
     V.append((X,Y,Z+rise*(1+.125*cos(p+sig))))
   F.append(tuple(q+k for k in range(n)));K.append(3)
   m=rg.choice((3,3,4,4,5,6))
   for k in range(2):
    for l in range(n):
     a=q+k*n+l;b=q+k*n+(l+1)%n
     F.append((a,b,b+n,a+n));K.append(m)
   F.append(tuple(q+2*n+k for k in range(n)));K.append(m)
  add(f'Rounded shingle in separated bank pocket {j+1}',V,F,K)
def qa():
 V=[o for o in S.objects if o.name.startswith(P)]
 assert len(V)==7,len(V)
 for o in V:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-5,o.name;bm.free()
 F=bvh(V,R);L=bvh(V[:1],R)
 untouched=fall=bank=openfloor=0;levels=[]
 for i in range(1,20):
  t=i/20
  for u in (-1.62,-1.42,1.42,1.62):
   x,y=loc(t,u);assert not F((x,y,14),(0,0,-1),8),(t,u);untouched+=1
  x,y=loc(t,0)
  q=F((x,y,14),(0,0,-1),8);assert q and q[1].endswith('low silt banks'),q
  levels.append(q[0][2]);assert q[0][2]-g(x,y)<.16
  for u in (-.5,.5):
   x,y=loc(t,u);q=L((x,y,14),(0,0,-1),8)
   assert q and .015<q[0][2]-g(x,y)<.34,(t,u,q);bank+=1
  for u in (-.84,0,.84):
   x,y=loc(t,u);q=O((x,y,14),(0,0,-1),8)
   assert not q or q[0][2]<g(x,y)-.05,(t,u,q)
   openfloor+=1
 assert levels[0]-levels[-1]>.60 and max(b-a for a,b in zip(levels,levels[1:]))<.05,levels
 return dict(stage='S452',closed_meshes=len(V),combined_rounded_shingle=162,unchanged_adjacent_turf_samples=untouched,bank_samples=bank,prior_features_clear=openfloor,downhill_m=round(levels[0]-levels[-1],4),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S452 south stormwash']='A shallow winding band of sorted storm grit and pocketed shingle lies along the existing slope just east of the bracken; the firmer pale banks leave a low central run and irregular ends.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
