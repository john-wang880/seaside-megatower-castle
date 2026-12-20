"""S520 south backshore wind shoulders."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S520 | '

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
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-129.1,-115.62),(-171.15,-166.45),(3.35,8.0))
old=[o for o in S.objects if not o.name.startswith(P)]
terrain=('V002 | western headland',)
G=bvh([o for o in old if o.name.startswith(terrain)],R)
E=bvh([o for o in old if not o.name.startswith(terrain+('Open sea |','Broken coastal surf','Distant ocean to the horizon'))],R)
D=[
 ('West shell-grit wind shoulder',-128.36,-123.47,-168.64,-168.74,1.56,.69,.82),
 ('East shell-grit wind shoulder',-122.46,-118.45,-168.83,-169.16,1.55,.91,2.16)]
def ground(x,y):
 q=G((x,y,7.9),(0,0,-1),4.55);assert q,(x,y)
 return q[0][2]
def smooth(a,b,x):
 q=max(0,min(1,(x-a)/(b-a)));return q*q*(3-2*q)
def geom(d,t,u):
 name,a,b,c,e,w,H,p=d
 env=max(0,sin(pi*t))**.66
 x=a+(b-a)*t+.13*env*u*sin(pi*t+p)
 m=c+(e-c)*t+.146*sin(4.4*t+p)+.13*sin(12.2*t+p)*env
 w2=w*(.57+.43*env)*(1+.095*sin(10.7*t+p)+.06*cos(22*t+p))
 y=m+w2*u;g=ground(x,y)
 rim=.70+.30*smooth(-.86,-.28,u)
 lift=H*env*(1-u*u)**1.19*rim*(.84+.108*cos(8.4*t+p)+.052*sin(18*t+p+u))
 z=g+lift-.044*(1-env)-.070*abs(u)**7
 return x,y,z,g
def tuft_origins():
 for i,d in enumerate(D):
  rng=Random(520860+i)
  for j in range(10):
   t=.11+.077*j+rng.uniform(-.023,.027)
   u=rng.uniform(-.17,.02) if j%4==2 else rng.uniform(.19,.56)
   x,y,z,g=geom(d,t,u)
   yield i,j,x,y,z,rng.uniform(.27,.51)
def build():
 C=bpy.data.collections.new(P+'South backshore | wind-grit shoulders');S.collection.children.link(C);M=[]
 for n,c,r in [('Damp shadowed sand',(.394,.363,.283),.94),('Shell-grit sheltered cap',(.546,.516,.383),.89),('Pale flint and shell streak',(.632,.588,.427),.87),('Sedge anchoring turf',(.359,.419,.236),.95),('Olive bent dune grass',(.343,.445,.179),.85),('Muted lime blade',(.468,.529,.265),.83),('Faded russet blade',(.503,.427,.227),.88)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;M.append(m)
 def mesh(n,V,F,K):
  name=P+n;me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();assert not me.validate()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  C.objects.link(bpy.data.objects.new(name,me))
 for d in D:
  N=88;Q=30;V=[];F=[];K=[]
  for lower in (0,1):
   for i in range(N+1):
    for j in range(Q+1):
     x,y,z,g=geom(d,i/N,-1+2*j/Q);V.append((x,y,g-.245 if lower else z))
  L=(N+1)*(Q+1)
  def face(a,k):F.append(tuple(a));K.append(k)
  for i in range(N):
   for j in range(Q):
    a=i*(Q+1)+j;b=a+Q+1;t=(i+.5)/N;u=-1+2*(j+.5)/Q
    w=u+.10*sin(19*t+d[-1])+.061*cos(39*t+d[-1])
    k=0 if w<-.61 else 2 if -.49<w<-.34 and i%19<16 else 3 if w>.29 or (.07<w<.28 and i%24 in (2,3,4,5)) else 1
    face((a,b,b+1,a+1),k);face((a+L,a+1+L,b+1+L,b+L),0)
  per=list(range(Q+1))+[i*(Q+1)+Q for i in range(1,N+1)]+[N*(Q+1)+j for j in range(Q-1,-1,-1)]+[i*(Q+1) for i in range(N-1,0,-1)]
  for a,b in zip(per,per[1:]+per[:1]):face((a,b,b+L,a+L),0)
  mesh(d[0],V,F,K)
 for i in range(2):
  V=[];F=[];K=[];rng=Random(52091+i)
  for ii,j,x,y,z,H in tuft_origins():
   if i!=ii:continue
   for k in range(13):
    a=k*2.399963+rng.uniform(-.23,.23);dx,dy=cos(a),sin(a)
    h=H*rng.uniform(.63,1.06);l=h*rng.uniform(.29,.88);r=rng.uniform(.008,.016);n=len(V);L=8
    for t in (q/(L-1) for q in range(L)):
     e=r*(.07+.93*(1-t)**.73);B=(x+.046*dx+(l*dx+.22*h)*t**1.47,y+.044*dy+l*dy*t**1.47,z-.036+h*(t-.06*t**3))
     for v in range(4):
      q=2*pi*v/4
      V.append((B[0]-dy*e*cos(q)+dx*.2*e*sin(q),B[1]+dx*e*cos(q)+dy*.2*e*sin(q),B[2]+.21*e*sin(q)))
    c=(4,5,4,6)[(k+j)%4]
    F.append(tuple(n+a for a in range(4)));K.append(4)
    for q in range(L-1):
     for v in range(4):
      a=n+4*q+v;b=n+4*q+(v+1)%4;F.append((a,b,b+4,a+4));K.append(c if q>0 else 4)
    F.append(tuple(n+4*(L-1)+a for a in range(4)));K.append(c)
  mesh(('West' if i==0 else 'East')+' clustered salt-bent sedges',V,F,K)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==4,len(obs)
 H=bvh(obs,R);soil=bvh([o for o in obs if 'wind shoulder' in o.name],R)
 probes=edges=gap=roots=0;peaks=[]
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-7 for e in bm.edges) and bm.calc_volume(signed=True)>1e-7,o.name;bm.free()
 for d in D:
  peak=0
  for i in range(1,57):
   for j in range(23):
    u=j/11-1;x,y,z,g=geom(d,i/57,u)
    q=E((x,y,7.9),(0,0,-1),4.55);assert not q or q[0][2]<g-.029,(d[0],i,j,x,y,z,g,q)
    if j in (0,22):assert -.122<z-g<-.060;edges+=1
    probes+=1;peak=max(peak,z-g)
  assert .4<peak<.90,(d,peak);peaks.append(round(peak,3))
 for i in range(12):
  x=-123.33+i*.069
  for j in range(28):
   y=-170.71+j*.132
   assert not H((x,y,7.9),(0,0,-1),4.54),(x,y);gap+=1
 for i,j,x,y,z,h in tuft_origins():
  q=soil((x,y,z+.25),(0,0,-1),.50)
  assert q and abs(q[0][2]-z)<.015,(i,j,x,y,z,q);roots+=1
 return dict(stage='S520',closed_geometry_batches=len(obs),bedded_wind_shoulders=2,rooted_sedge_clusters=roots,older_geometry_clearance_probes=probes,buried_margin_samples=edges,retained_runoff_gap_rays=gap,wind_shoulder_relief_m=peaks,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S520 South backshore wind shoulders']='Two shell-grit mounds with salt-bent sedge groups preserve a bare runoff break between the lower slate bedding and landward shingle. Static terrain.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
