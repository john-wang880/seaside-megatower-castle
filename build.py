"""S471 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S471 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
old=[o for o in S.objects if not o.name.startswith(P)]
L,H=25.559,28.769
R=((25.48,28.85),(42.10,43.42),(29.72,30.38))
wall=bvh([o for o in old if o.name.startswith(('S101 | bonded rear wall core 1','S101 | staggered dressed rear wall field'))],R)
bench=bvh([o for o in old if o.name=='S101 | prep full stone worktop'],R)
C=None;M=[]
def mat(n,c,rough):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
 f=m.node_tree;b=f.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough
 if rough<.51:b.inputs['Coat Weight'].default_value=.21
 return m
def msolid(n,V,F,keys,smooth=False):
 m=bpy.data.meshes.new(P+n);m.from_pydata(V,[],F)
 for q in M:m.materials.append(q)
 for p,k in zip(m.polygons,keys):p.material_index=k;p.use_smooth=smooth and len(p.vertices)==4
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o);return o
def xlong(n,ends,P2,k,smooth=False):
 N=len(P2);v=[(x,y,z) for x in ends for y,z in P2]
 f=[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]
 f.extend((j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N))
 return msolid(n,v,f,[k]*len(f),smooth)
def zzfield(n,polys):
 V=[];F=[];K=[]
 for q,k,back,front,r in polys:
  N=len(q);a=len(V);cx=sum(x for x,z in q)/N;cz=sum(z for x,z in q)/N
  for y,d in ((back,1),(front-.0018,1),(front,.97)):
   V.extend((cx+(x-cx)*d*r,y,cz+(z-cz)*d*r) for x,z in q)
  F.extend([tuple(a+i for i in range(N-1,-1,-1)),tuple(a+2*N+i for i in range(N))])
  K.extend((k,k))
  for i in (0,N):
   for j in range(N):
    h=a+i+j;t=a+i+(j+1)%N
    F.append((h,t,t+N,h+N));K.append(k)
 return msolid(n,V,F,K)
def box(x0,x1,z0,z1):return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def put(q,k,r=.98):return q,k,42.224,42.2545,r
def build():
 global C,M
 C=bpy.data.collections.new(P+'S101 prep wall | glazed worktop cove and cut panels');S.collection.children.link(C)
 M=[mat('Warm-gray mineral bed',(.255,.242,.192),.86),mat('Deep sea-green cove glaze',(.100,.285,.260),.38),
    mat('Shell-white hand glaze',(.547,.508,.390),.43),mat('Mist-blue glazed field',(.248,.395,.399),.41),
    mat('Darker wave tile',(.138,.307,.314),.44),mat('Feathered olive-grey tone',(.339,.411,.343),.49),
    mat('Amber line enamel',(.451,.267,.107),.38)]
 # Smooth concave quarter-round. The lower return overlaps the rear edge of the worktop.
 z0=29.9282;rad=.074
 outline=[(42.198,29.916),(42.325,29.916),(42.325,z0)]
 outline.extend((42.325-rad*sin(pi*i/32),z0+rad*(1-cos(pi*i/32))) for i in range(1,17))
 outline.extend([(42.248,30.012),(42.198,30.012)])
 xlong('Continuous quarter-round cleanable cove',(L,H),outline,1,True)
 # Common low backing lies beneath all three existing shelf supports.
 xlong('Continuous thin lime bed below the corbels',(L,H),[(42.197,29.997),(42.235,29.997),(42.235,30.112),(42.197,30.112)],0)
 xlong('Continuous amber roll below the shelf shoes',(L,H),[(42.224,30.104),(42.251,30.104),(42.256,30.110),(42.254,30.118),(42.224,30.118)],6)
 D=[]
 for j in range(31):
  a=L+(H-L)*j/31;b=L+(H-L)*(j+1)/31;c=(a+b)/2
  q=box(a,b,30.006,30.104)
  D.append(put(q,(3,2,5,2,3,2,4)[j%7]))
 zzfield('Thirty-one narrow lower cove tiles',D)
 for i,(a,b) in enumerate(((25.817,27.155),(27.248,28.645))):
  xlong('Lime bedding between the existing brackets '+str(i),(a,b),[(42.197,30.116),(42.235,30.116),(42.235,30.274),(42.197,30.274)],0)
  xlong('Dark green upper bead '+str(i),(a,b),[(42.223,30.258),(42.252,30.258),(42.260,30.265),(42.254,30.273),(42.223,30.273)],1)
  F=[];G=[]
  for j in range(13):
   x=a+(b-a)*j/13;X=a+(b-a)*(j+1)/13
   lo=lambda t:30.189+.018*sin(t*2*pi/6+.35*i)
   A=(x,lo(j));B=(X,lo(j+1));C0=(x,lo(j)+.027);D0=(X,lo(j+1)+.027)
   F.extend([put([(x,30.119),(X,30.119),B,A],2 if j%4!=1 else 5),
             put([A,B,D0,C0],1 if (j+i)%3!=1 else 4),
             put([C0,D0,(X,30.259),(x,30.259)],3 if j%3 else 5)])
   if j in (2,6,10):
    cx=(x+X)/2;cz=lo(j+.5)+.0135
    G.append(([(cx-.016,cz),(cx,cz-.008),(cx+.016,cz),(cx,cz+.008)],6,42.254,42.2563,1))
  zzfield('Paired sea-current glaze panel '+str(i+1),F)
  zzfield('Fired amber tide marks '+str(i+1),G)
def qa():
 objs=[o for o in S.objects if o.name.startswith(P)];assert len(objs)==12,len(objs)
 for o in objs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 25.558<x<28.77 and 42.195<y<42.326 and 29.913<z<30.276,(o.name,tuple(v.co))
 g=bvh(objs,R);b=0;support=0;board=0
 for j in range(161):
  x=L+.009+(H-L-.018)*(j+.1)/161
  r=bench((x,42.296,30.15),(0,0,-1),.4)
  assert r and abs(r[0][2]-29.929)<.0006,r
  q=g((x,42.297,29.86),(0,0,1),.1)
  assert q and q[0][2]<29.929,q;b+=1
  for z in (30.016,30.073):
   r=wall((x,42.3,z),(0,-1,0),.13)
   q=g((x,42.165,z),(0,1,0),.125)
   assert r and q and q[0][1]<r[0][1],(r,q);support+=1
  for y in (42.347,42.40,42.55,42.78,43.12,43.29):
   assert not g((x,y,30.32),(0,0,-1),.45);board+=1
 corbel=0
 for a,e in ((25.74,25.803),(27.17,27.233),(28.66,28.723)):
  for j in range(9):
   x=a+(e-a)*(j+.15)/9
   for k in range(16):
    z=30.126+k*.009
    assert not g((x,42.45,z),(0,-1,0),.28);corbel+=1
 return dict(stage='S471',continuous_cove_length_m=3.21,wall_wash_panels=2,closed_parts=len(objs),bench_bearings=b,masonry_bearings=support,clear_working_surface_and_board=board,clear_corbel_probes=corbel,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S471 Prep wall cove']='A quarter-round green glazed cove and two framed tidal-glaze panels seat behind the S101 prep worktop, with existing shelf corbels left in full view.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
