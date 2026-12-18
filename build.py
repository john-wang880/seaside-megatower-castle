"""S462 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S462 | '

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
from math import sin,cos,tau,sqrt
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-211,-199),(-90,-74),(12,24))
old=[o for o in S.objects if not o.name.startswith(P)]
land=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
trail=bvh([o for o in old if o.name.startswith('S234 |')],R)
def hit(F,x,y):return F((x,y,24),(0,0,-1),12)
def z(x,y):
 q=hit(land,x,y);assert q,(x,y);return q[0][2]
runs=((-87.18,-82.86),(-81.03,-76.72))
def wall_x(y):return -202.49-.027*(y+81.94)**2+.038*sin((y+81.94)*2.17)
def build():
 C=bpy.data.collections.new(P+'West saddle | dry stone wind cheeks and rough turnout');S.collection.children.link(C)
 palette=[
  ('Slate warm old core',(.351,.342,.286)),('Grey green weathered stone',(.400,.433,.380)),('Cool slate bedding',(.281,.348,.349)),('Old pale quartz sand',(.560,.535,.433)),
  ('Baked tan cap',(.489,.452,.357)),('Lichen olive cap',(.430,.459,.306)),('Dark stone joint',(.302,.303,.239)),
  ('Lighter dusty footing',(.474,.436,.326)),('Ochre inner shoulder',(.492,.399,.262)),('Moss near foot',(.364,.393,.255))]
 M=[]
 for n,c in palette:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.91;M.append(m)
 def add(n,V,F,K):
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 def stone(n,y0,y1,u0,u1,r0,r1,i,r):
  V=[];F=[];K=[];radius=(y1-y0)
  A=[(u0+.058,y0),(u1-.064,y0+.006),(u1,y0+.093*radius),(u1+.011,y1-.075*radius),(u1-.066,y1),(u0+.069,y1-.006),(u0,y1-.077*radius),(u0-.008,y0+.100*radius)]
  u=(u0+u1)/2;y=(y0+y1)/2
  dev=[r.uniform(-.023,.023) for p in A]
  for t,h,k in ((.88,r0,.43),(1,r0+.044,0),(.94,r1-.040,.63),(.79,r1,1)):
   for j,(a,b) in enumerate(A):
    b=y+(b-y)*t;a=u+(a-u)*t;x=wall_x(b)+a
    V.append((x,b,z(x,b)+h+k*dev[j]))
  F.append(tuple(range(8)));K.append(6)
  for q in range(3):
   for j in range(8):
    k=(j+1)%8;F.append((8*q+j,8*q+k,8*(q+1)+k,8*(q+1)+j))
    K.append(r.choice((1,3,4,5)) if q==2 else i if q==1 else 6)
  F.extend([(24,25,26,27),(24,27,28,29),(24,29,30,31)]);K.extend([i if r.random()<.52 else 5,4 if i!=2 else 1,3 if r.random()<.32 else i])
  add(n,V,F,K)
 for j,(ya,yb) in enumerate(runs):
  r=Random(79920+52*j)
  for course,(u0,u1,h0,h1) in enumerate(((-.39,.33,-.14,.215),(-.33,.27,.202,.420),(-.30,.24,.406,.595),(-.34,.29,.583,.755))):
   a=ya+.13*course; b=yb-.12*course;n=(10,9,9,8)[course]
   hs=[a]+[a+(b-a)*i/n+r.uniform(-.105,.105) for i in range(1,n)]+[b]
   for i,(l,h) in enumerate(zip(hs,hs[1:])):
    l+=r.uniform(.009,.017);h-=r.uniform(.009,.016)
    f=.84+.16*sin((i+.3)*math.pi/n);d=r.uniform(-.028,.024);key=r.choice((0,0,1,2,4,7))
    stone(f'Wind cheek {j+1}, course {course+1}, hand set {i+1:02d}',l,h,u0+d,u1+d,h0*f,h1*f,key,r)
 # Irregular low gravel shoulder, kept outside the existing walking mesh.
 r=Random(14537);X=-203.68;Y=-81.95
 rings=[];N=96
 for t,a in ((.13,.038),(.44,.057),(.73,.044),(1,.008),(1,-.092),(.62,-.11),(.13,-.107)):
  A=[]
  for j in range(N):
   th=tau*j/N;y=Y+3.6*t*sin(th)*(1+.10*cos(th*3.0));x=X+1.06*t*cos(th)*(1+.14*sin(th*3.0))
   if hit(trail,x,y):x=max(x,-204.52)
   A.append((x,y,z(x,y)+a+.009*sin(8*th+t)))
  rings.append(A)
 V=sum(rings,[]);F=[tuple(range(N))];K=[7]
 for i in range(len(rings)-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;F.append((a,b,b+N,a+N));K.append(7 if i<3 else 6)
 F.append(tuple(range((len(rings)-1)*N,len(rings)*N)));K.append(6)
 add('Grounded feathered grit pocket beside the old walk',V,F,K)
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==73,len(V)
 for o in V:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1e-6,o.name;b.free()
  for v in o.data.vertices:
   x,y,h=v.co;assert not hit(trail,x,y) and -.175<h-z(x,y)<.80,(o.name,tuple(v.co))
 T=bvh(V,R)
 passed=0;cap=0;seats=0;gap=0
 for i in range(61):
  y=-88.3+i*.209
  for x in (-208.40,-208,-207.62,-207.11,-206.64,-206.24,-205.81,-205.36):
   if hit(trail,x,y):
    assert not hit(T,x,y)
    passed+=1
 assert passed>335,passed
 for a,b in runs:
  for i in range(16):
   y=a+.48+(b-a-.96)*(i+.5)/16
   for d in (-.16,0,.15):
    x=wall_x(y)+d;q=hit(T,x,y)
    if q and 'course 4' in q[1]:assert .54<q[0][2]-z(x,y)<.81,q;cap+=1
    q0=T((x,y,z(x,y)-.17),(0,0,1),.27)
    if q0 and 'course 1' in q0[1]:assert q0[0][2]<z(x,y);seats+=1
 for y in (-82.68,-82.34,-81.99,-81.64,-81.31):
  for x in (-202.03,-201.85,-201.7):
   assert not hit(T,x,y);gap+=1
 assert cap>65 and seats>65,(cap,seats)
 return dict(stage='S462',closed_parts=len(V),wind_cheek_runs=2,old_walk_clearance_samples=passed,upper_coping_probes=cap,ground_bearings=seats,open_view_gap_probes=gap,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S462 West saddle turnout']='Short curved dry-stone cheeks shelter a small grit turnout beside S234; the main route and the opening toward the downslope view remain unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
