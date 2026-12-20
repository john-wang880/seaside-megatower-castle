"""S512 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S512 | '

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
from math import sin,cos,pi,tau
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((42.5,65),(68,89),(13,38))
E=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in E if o.name.startswith('V010 | headland')],R)
O=bvh([o for o in E if o.name.startswith(('S367 |','S442 |','S423 |'))],R)
def ground(x,y):
 p=G((x,y,36),(0,0,-1),23);assert p,(x,y);return p[0][2]
targets=[(46.5,75.5,5.15,1.85),(53.0,74.0,5.92,2.02),(59.0,73.5,5.58,1.87),(49.5,85.5,4.52,1.55)]
choices=[]
for x,y,h,w in targets:
 for dx,dy in [(0,0),(-.45,.32),(.45,-.35),(-.63,-.31),(.72,.48),(-.87,.64),(.29,1.04),(-.32,-.91),(1.15,-.60),(-1.05,-.81),(-.5,1.35),(.77,1.09),(.61,-1.22),(-.95,1.28),(1.46,-.24),(-1.43,-.25)]:
  a,b=x+dx,y+dy
  samples=[(a,b)]+[(a+r*cos(k*tau/12),b+r*sin(k*tau/12)) for r in (.35,.78,1.10) for k in range(12)]
  if not all((q:=O((u,v,36),(0,0,-1),23)) is None or q[0][2]<ground(u,v)+.07 for u,v in samples):continue
  if not all(math.hypot(a-u,b-v)>3.6 for u,v,_,_ in choices):continue
  choices.append((a,b,h,w));break
 else: raise ValueError(('no grounded position outside the old ribs and branches',x,y))
sites=choices
def build():
 C=bpy.data.collections.new(P+'Northeast frost ribs | wind-shaped pine shelter');S.collection.children.link(C)
 colors=(('Dark lower bark',(.192,.137,.106)),('Warm ridged bark',(.316,.213,.132)),('Sunburnt russet upper bark',(.422,.254,.145)),('Deep pine shade',(.112,.214,.173)),('Cobalt green needle pad',(.193,.339,.236)),('Wind-facing needle tips',(.266,.399,.251)),('Sage outer new shoots',(.350,.436,.301)),('Damp inner green',(.144,.264,.189)))
 M=[]
 for n,c in colors:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.83;M.append(m)
 def save(name,A):
  V,F,K=A;me=bpy.data.meshes.new(P+name);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+name,me);C.objects.link(o)
 def stem(A,pts,rs,sides,i,upper=False):
  V,F,K=A;c=len(V);L=len(pts);N=sides
  for j,(q,r) in enumerate(zip(pts,rs)):
   t=(pts[min(j+1,L-1)]-pts[max(j-1,0)]).normalized();U=t.cross(Vector((.61,.78,.017))).normalized();W=t.cross(U)
   for k in range(N):
    a=tau*k/N;rr=r*(1+.15*sin(3*a+i+.3*j)+.08*cos(5*a-.4*j))
    V.append(tuple(q+rr*(cos(a)*U+sin(a)*W)))
  F.append(tuple(range(c,c+N)));K.append(0)
  for j in range(L-1):
   for k in range(N):
    a=c+j*N+k;b=c+j*N+(k+1)%N
    F.append((a,b,b+N,a+N));K.append(2 if (upper or j>=3) and (i+k+j)%5 in (0,2) else 0 if (i+k)%4==1 else 1)
  c+=N*(L-1);F.append(tuple(range(c,c+N)));K.append(2)
 def pad(A,p,L,W,H,angle,index,rng):
  V,F,K=A;c=len(V);N=13;rows=6;U=Vector((cos(angle),sin(angle),0));B=Vector((-sin(angle),cos(angle),0));Z=Vector((0,0,1))
  V.append(tuple(p-Z*H*.83-U*L*.08))
  for j in range(1,rows):
   t=pi*j/rows
   for k in range(N):
    a=tau*k/N;r=1+.085*sin(3*a+index)+.12*cos(5*a-j)+rng.uniform(-.07,.07)
    x=L*(r*sin(t)*cos(a)+.16*(j/rows-.35));y=W*r*sin(t)*sin(a);z=H*(-cos(t)+.085*cos(a*3+j)+.103*sin(a+index))
    V.append(tuple(p+x*U+y*B+z*Z))
  V.append(tuple(p+Z*H*1.14+U*L*.16))
  for k in range(N):
   q=(k+1)%N;F.append((c,c+1+k,c+1+q));K.append(3)
   for j in range(rows-2):
    a=c+1+j*N;F.extend(((a+k,a+q,a+q+N),(a+k,a+q+N,a+k+N)))
    M0=(3,7,4,7,4) if j<2 else (4,5,4,5,6,5)
    K.extend((M0[(k//2+j+index)%len(M0)],)*2)
   a=c+1+(rows-2)*N;F.append((a+k,a+q,len(V)-1));K.append(5 if (index+k)%4 else 6)
 for i,(x,y,h,w) in enumerate(sites):
  rng=Random(512078+i*31);g=ground(x,y);A=([],[],[]);B=([],[],[])
  wind=Vector((-.38,-.923,.0));side=Vector((.923,-.38,0));Z=Vector((0,0,1));o=Vector((x,y,g))
  def P0(t):
   return o+Z*h*t+wind*(h*(.038*t+.19*t*t))+side*(.16*sin(5.2*t+i)*sin(pi*t))
  r0=h*.037
  P1=[o-Z*.34]+[P0(t) for t in (.07,.22,.42,.62,.82,1.0)]
  stem(A,P1,[r0*t for t in (1.36,1.13,1.01,.70,.48,.27,.08)],12,i)
  for k in range(4):
   a=k*tau/4+i*.34;D=Vector((cos(a),sin(a),0));L=rng.uniform(.49,.94);q=o+D*L;q.z=ground(q.x,q.y)
   p=o+D*(L*.39);p.z=ground(p.x,p.y)+.07
   stem(A,[o+Z*.022,p,q-Z*.15],[r0*.55,r0*.25,r0*.055],8,k+i)
  def canopy(p,a,s,j):
   pad(B,p,s*.68,s*.44,s*.29,a,j,rng)
   for k in range(4):
    aa=a+k*2.399963+j*.21;D=Vector((cos(aa),sin(aa),0));zz=s*rng.uniform(.025,.19)
    p0=p+D*s*rng.uniform(.29,.53)+Z*zz
    pad(B,p0,s*rng.uniform(.32,.49),s*rng.uniform(.19,.31),s*rng.uniform(.15,.30),aa,j+k+1,rng)
  for j in range(8):
   t=.37+.067*j;angle=j*2.399963+i*.714;s=rng.uniform(.83,1.13)*w*(1-.50*(t-.43)/.41)
   if j<3:s*=.89
   D=Vector((cos(angle),sin(angle),0));Q=P0(t);q=Q+(D*.64+wind*.22)*s+Z*h*.078;e=q+(D*.40+wind*.17)*s+Z*h*.083
   stem(A,[Q,q,e],[r0*(.42-.024*j),r0*.17,r0*.033],8,j+i,True)
   for sign in (-1,1):
    v=Vector((-D.y*sign,D.x*sign,0));u=q.lerp(e,.57)+(v*.29+wind*.30)*s+Z*h*.089
    stem(A,[q,q.lerp(u,.56)+Z*h*.024,u],[r0*.14,r0*.088,r0*.019],7,j,True)
    canopy(u+Z*.028,angle+sign*.31,s*.58,j)
   canopy(e+Z*h*.025,angle,s*.69,j)
  canopy(P0(1.0),i*.53,w*.76,15)
  save(f'{i+1:02d} | swept upright and stepped russet limbs',A);save(f'{i+1:02d} | flat irregular wind-pruned needle crown',B)
def qa():
 ob=[o for o in S.objects if o.name.startswith(P)];assert len(ob)==8
 R0=[]
 for o in ob:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>.075,o.name;b.free()
  assert all(42.6<v.co.x<61.08 and 68.1<v.co.y<88.0 and 16<v.co.z<36.8 for v in o.data.vertices),o.name
 roots=clear=crown=breaks=0
 T=bvh(ob,R)
 for i,(x,y,h,w) in enumerate(sites):
  z=ground(x,y);stem=next(o for o in ob if o.name.startswith(P+f'{i+1:02d} | swept'))
  con=next(o for o in ob if o.name.startswith(P+f'{i+1:02d} | flat'))
  top=max(v.co.z for v in con.data.vertices)
  assert 1.015*h<top-z<1.275*h,(x,y,top,z,h)
  crown+=1
  anchor=[v.co for v in stem.data.vertices if math.hypot(v.co.x-x,v.co.y-y)<.49]
  assert min(v.z for v in anchor)<z-.27 and max(v.z for v in anchor)>z+.45
  for r in (.28,.65,.92):
   for j in range(16):
    a=j*tau/16;u=x+r*cos(a);v=y+r*sin(a)
    q=O((u,v,36),(0,0,-1),23)
    assert not q or q[0][2]<ground(u,v)+.075,(x,y,u,v,q)
    clear+=1
  for v in list(stem.data.vertices)[:12]:
   assert v.co.z<ground(v.co.x,v.co.y)-.12
   roots+=1
 for i in range(13):
  x=61.2+i*.137
  for j in range(36):
   y=69.2+j*.49
   assert not T((x,y,37),(0,0,-1),24),(x,y)
   breaks+=1
 return dict(stage='S512',wind_pruned_pines=len(sites),sites=sites,closed_batches=8,buried_trunk_vertices=roots,existing_rib_and_old_tree_separation_probes=clear,crown_height_checks=crown,whitebeam_buffer_probes=breaks,old_mesh_digest=digest())
d=digest()
if not verify: build(); bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S512 Northeast frost rib pine shelter']='Four wind-shaped maritime pines fit between the older stone ribs, creating a taller evergreen layer while preserving the east gap toward the whitebeam.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
