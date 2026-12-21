"""S528 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S528 | '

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
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);verify='verify' in args
R=((-264,-242),(-129.2,-119.9),(4,21.8))
old=[o for o in S.objects if not o.name.startswith(P)]
T=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
E=bvh([o for o in old if not o.name.startswith(('V002 | western headland','Open sea |','Broken coastal surf','Distant ocean'))],R)
N=103
def path(t):
 return -244.02-17.64*t,-123.047-3.32*t+.38*sin(2*pi*t)+.135*sin(5*pi*t)
def half(t):
 return (.47+.19*sin(2.2*pi*t)**2+.54*t*t)*(.54+.46*sin(pi*t)**.53)
def top(x,y):
 g=T((x,y,21.4),(0,0,-1),17.2)
 assert g,(x,y)
 return g[0][2]
pal=[('Wetted umber and slate fines',(.228,.238,.213),.86),('Olive bank silt',(.360,.373,.283),.93),('Warmer deposited grit',(.459,.419,.325),.93),('Struck blue slate',(.278,.348,.364),.75),('Pale old flint',(.524,.506,.431),.88),('Mossed sheltered sediment',(.291,.351,.247),.94),('Dark clay silt',(.272,.259,.209),.91)]
def build():
 C=bpy.data.collections.new(P+'Rainwash trace and graded sediment');S.collection.children.link(C)
 M=[]
 for name,color,rough in pal:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*color,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;M.append(m)
 def obj(name,V,F,K):
  name=P+name;m=bpy.data.meshes.new(name);m.from_pydata(V,[],F)
  for mat in M:m.materials.append(mat)
  for f,k in zip(m.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(name,m);C.objects.link(o)
 def sweep(name,rs,kc):
  n=len(rs[0]);V=sum(rs,[]);z=len(rs)
  F=[tuple(reversed(range(n)))];K=[1]
  for i in range(z-1):
   for j in range(n):
    a=i*n+j;b=i*n+(j+1)%n;v=(a,b,b+n,a+n)
    ks=kc(i,j)
    if j< n-3 and (i+j)%2:
     F.extend(((v[0],v[1],v[2]),(v[0],v[2],v[3])));K+=list(ks)
    else:F.append(v);K.append(ks[0])
  F.append(tuple(range((z-1)*n,z*n)));K.append(1)
  obj(name,V,F,K)
 rings=[]
 for i in range(N):
  t=i/(N-1);x,y=path(t);w=half(t)*(1+.075*sin(i*.61)+.027*cos(i*2.2))
  r=[]
  for j,(q,h) in enumerate([(-1.00,-.081),(-.83,.058),(-.62,.119),(-.36,.080),(-.16,.060),(0,.076),(.19,.067),(.38,.093),(.62,.125),(.83,.058),(1.00,-.067),(.79,-.225),(-.78,-.214)]):
   sy=y+w*q+.039*sin(j*1.8+i*.57)*(1-abs(q)/3);sx=x
   if j==5:sy=y
   r.append((sx,sy,top(sx,sy)+h+(.012*sin(i*.49+j*.69) if h>0 else 0)))
  rings.append(r)
 def bedmat(i,j):
  d=[1,2,2,6,0,0,6,2,5,1,1,1,1][j]
  v=(i*73+j*37)%19
  return d,(3 if v<2 and 1<=j<=8 else d)
 sweep('Continuous inset shingle wash with damp channel',rings,bedmat)
 for i,(a,b,s) in enumerate(((.055,.264,1),(.25,.48,-1),(.56,.77,1),(.74,.966,-1))):
  rs=[]
  for j in range(26):
   t=j/25;u=a+(b-a)*t;x,y=path(u);q=.68*half(u)
   m=.10+.90*sin(pi*t)**.66
   sec=[(.63,-.087),(.81,.097),(1.04,.21),(1.35,.244),(1.70,.118),(2.07,-.083),(1.83,-.22),(.78,-.20)]
   r=[]
   for k,(r0,h) in enumerate(sec):
    Y=y+s*(q*r0+.018*sin(j*.72+k*.53));r.append((x,Y,top(x,Y)+(h*m if h>0 else h)))
   rs.append(r)
  sweep(f'Graded {i+1} bank bar with irregular buried margin',rs,lambda j,k:((6,6,2,2,1,5,5,1)[k],(4 if (j+3*k)%17==0 and k<4 else (6,6,2,2,1,5,5,1)[k])))
 rng=Random(52827)
 for i in range(34):
  t=.07+.87*(i+.25+rng.uniform(0,.5))/34;x,y=path(t);w=half(t)
  s=1 if i%5 in (0,1,3) else -1
  y+=s*w*rng.uniform(.63,1.06);x+=rng.uniform(-.08,.08)
  r=rng.uniform(.09,.256);b=r*rng.uniform(.61,1.10);h=rng.uniform(.06,.22);ang=rng.uniform(0,pi)
  v=[];n=8
  for k,(scale,z) in enumerate(((.78,-.14),(1.0,.095),(.50,.11+h))):
   for j in range(n):
    t=j*pi/4;u=cos(t)*r*scale;v0=sin(t)*b*scale
    X=x+u*cos(ang)-v0*sin(ang);Y=y+u*sin(ang)+v0*cos(ang)
    v.append((X,Y,top(X,Y)+z+.009*sin(j+k)))
  f=[tuple(reversed(range(n)))]+[(k+j,k+(j+1)%n,k+n+(j+1)%n,k+n+j) for k in (0,n) for j in range(n)]+[tuple(range(2*n,3*n))]
  j=(3,4,3,6,2)[i%5];obj(f'Bedded flank flint {i+1:02d}',v,f,[j]*len(f))
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==39
 buried=feat=0;clashes=[]
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co;h=z-top(x,y)
   if h<-.04:buried+=1
   if h>.036:
    q=E((x,y,z+.19),(0,0,-1),h+.189)
    if q and q[0][2]>z-h+.025:clashes.append((o.name,tuple(v.co),q))
    feat+=1
 assert not clashes,(len(clashes),clashes[::max(1,len(clashes)//9)][:9])
 H=bvh(obs,R);current=[];exact=0;flank=0
 for i in range(82):
  t=(i+.30)/82;x,y=path(t);g=top(x,y)
  for j in (-.16,0,.16):
   Y=y+j*half(t);p=H((x,Y,21.4),(0,0,-1),17.2)
   assert p and p[1].startswith(P+'Continuous'),(i,j,p)
   assert .020<p[0][2]-top(x,Y)<.126,(x,Y,p)
   exact+=1
   if j==0:current.append(p[0][2])
  for j in (-2.0,-1.8,1.8,2.0):
   Y=y+j*half(t);assert not H((x,Y,21.4),(0,0,-1),17.2),(x,Y,j)
   flank+=1
 falls=[a-b for a,b in zip(current,current[1:])]
 assert min(falls)>.006 and current[0]-current[-1]>5.4,(min(falls),current[0]-current[-1])
 return dict(stage='S528',closed_terrain_meshes=len(obs),buried_vertices=buried,prior_feature_clearance_probes=feat,clear_damped_bed_probes=exact,unblocked_fringe_probes=flank,minimum_sample_fall_m=round(min(falls),4),net_sample_fall_m=round(current[0]-current[-1],4),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S528 Southwest rainwash']='Fitted dry weathered runnel and gravel bars below wetland flank. Original pools, rocks and plants unchanged; no moving water simulation.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
