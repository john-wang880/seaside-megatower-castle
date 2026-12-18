"""S456 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S456 | '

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
R=((57,74),(-67,-54),(-4,4))
old=[o for o in S.objects if not o.name.startswith(P)]
rock=bvh([o for o in old if o.name.startswith(('S438 |','V008 | coastal rock','S300 |','V010 | headland'))],R)
water=bvh([o for o in old if o.name.startswith('Open sea |')],R)
site=((59.01,-65.30,1.23,.29,-.19),(62.07,-63.91,1.32,.52,.22),(68.16,-60.28,.47,.68,.24),(71.92,-60.41,.62,.46,.51),(62.92,-57.56,.94,.41,-.12),(65.75,-55.22,1.48,.30,.07))
def pick():
 L=[]
 for j,(cx,cy,a,b,w) in enumerate(site):
  r=Random(84061+j*215);A=[]
  for n in range(870):
   if len(A)>=92:break
   t=r.uniform(0,tau);z=sqrt(r.random());u=a*z*cos(t)*(1+.13*cos(3*t+j));v=b*z*sin(t)+.093*sin(3*u+j)
   x=cx+u*cos(w)-v*sin(w);y=cy+u*sin(w)+v*cos(w)
   q=rock((x,y,3),(0,0,-1),6);h=water((x,y,3),(0,0,-1),6)
   if not q or not h or not q[1].startswith('S438 |') or not (.025<q[0][2]<.49) or not (q[0][2]-h[0][2]>.24):continue
   rx=.068;near=[rock((x+dx,y+dy,3),(0,0,-1),6) for dx,dy in ((rx,0),(-rx,0),(0,rx),(0,-rx))]
   if any(not z or not z[1].startswith('S438 |') or abs(z[0][2]-q[0][2])>.065 for z in near):continue
   if any((x-u)**2+(y-v)**2<.0043 for u,v,*_ in A):continue
   dzx=(near[0][0][2]-near[1][0][2])/(2*rx);dzy=(near[2][0][2]-near[3][0][2])/(2*rx)
   A.append((x,y,q[0][2],dzx,dzy))
  assert len(A)>=(42 if j<5 else 30),(j,len(A));L.append(A)
 return L
placed=pick()
def build():
 C=bpy.data.collections.new(P+'Southeast shelves | six mussel and limpet tide bands');S.collection.children.link(C)
 palette=(('Indigo mussel rim',(.102,.181,.232)),('Lapis wet blue',(.159,.251,.298)),('Graphite hinge',(.083,.132,.154)),('Cold rib sheen',(.269,.347,.366)),('Teal scoured ridge',(.190,.304,.305)),('Bleached limpet edge',(.575,.576,.463)),('Limpet shadow union',(.333,.380,.326)),('Pale eroded radial ridges',(.666,.641,.499)),('Warm ivory worn crest',(.699,.666,.544)))
 M=[]
 for n,c in palette:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.56 if len(M)<5 else .8;M.append(m)
 def add(n,D):
  V,F,K=D;me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 def shell(D,S,m,pattern):
  V,F,K=D;start=len(V);N=len(S[0]);V.extend(sum(S,[]))
  F.append(tuple(start+i for i in range(N)));K.append(m[0])
  for j in range(len(S)-1):
   for i in range(N):
    a=start+j*N+i;b=start+j*N+(i+1)%N;F.append((a,b,b+N,a+N));K.append(pattern(i,j,m))
  F.append(tuple(start+(len(S)-1)*N+i for i in range(N)));K.append(m[-1])
 for j,L in enumerate(placed):
  pools=[([],[],[]),([],[],[])];r=Random(67153+j*9)
  for i,(x,y,z,dx,dy) in enumerate(L):
   typ=1 if (i*7+j*4)%17 in (2,5,12,16) else 0
   w=r.uniform(.025,.045);l=r.uniform(.048,.081) if typ==0 else r.uniform(.034,.061);h=r.uniform(.031,.069) if typ==0 else r.uniform(.022,.048)
   angle=.46*j+r.uniform(-.86,1.07);c=cos(angle);s=sin(angle);N=14 if typ==0 else 16;v0=r.uniform(0,tau)
   L0=[]
   for k,(rad,rise,xc) in enumerate(((.78,-.023,0),(1,.011,0),(.88,.47,.045),(.61,.83,.11),(.27,.99,.16),(.084,1.018,.18)) if typ==0 else ((.73,-.021,0),(1,.008,0),(.81,.27,.04),(.55,.56,.08),(.30,.87,.15),(.083,.97,.20))):
    A=[]
    for n in range(N):
     t=tau*n/N;f=rad*(1+(.060 if typ==0 else .12)*cos((4 if typ==0 else 8)*t+v0))
     u=l*(f*cos(t)+xc);v=w*f*sin(t)*(1+(0 if typ else .28*cos(t)))
     X=c*u-s*v;Y=s*u+c*v;H=rise if k==0 else h*rise*(1+.056*sin(t+v0))
     A.append((x+X,y+Y,z+dx*X+dy*Y+H))
    L0.append(A)
   if typ:
    shell(pools[typ],L0,[6,5,8],lambda i,j,m: 6 if j==0 else 7 if i%2==0 else 5 if j<3 else 8)
   else:
    shell(pools[typ],L0,[2,1 if j%2 else 4,1],lambda i,j,m: 2 if j==0 else (0 if j==1 else 3) if i in (1,2,8,9) else m[1] if j!=3 else 4)
  add(f'{j+1} contoured dark mussel colony',pools[0]);add(f'{j+1} pale limpet ribs beside colony',pools[1])
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==12
 for o in V:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-6,o.name;bm.free()
 N=bvh(V,R);roots=clear=bare=0
 for L in placed:
  for x,y,z,_,_ in L:
   q=N((x,y,z-.033),(0,0,1),.034);assert q and abs(q[0][2]-z)<.04,(x,y,z,q);roots+=1
 for y in (-66.56,-62.53,-61.93,-58.53,-54.64):
  for x in (58.0,59.6,61.2,62.8,64.4,66,67.6,69.2,70.8,72.4):
   assert not N((x,y,3),(0,0,-1),6),(x,y);clear+=1
 for x,y in ((61,-65.15),(61.6,-65.12),(70.3,-60.40),(70.09,-59.84),(65.77,-56.54),(66.33,-56.37)):
  q=rock((x,y,3),(0,0,-1),6)
  assert q and not N((x,y,3),(0,0,-1),6),(x,y,q);bare+=1
 return dict(stage='S456',closed_colony_assemblies=len(V),shells_bedded_against_original_slate=roots,water_and_shelf_gaps_open=clear,old_exposed_rock_points_bare=bare,colony_counts=[len(x) for x in placed],old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S456 southeast tide shelf shell bands']='Six low bands of blue mussel shells and pale ribbed limpets bed into the outer old slate shelves. No new rock, sediment or change to water level.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
