"""S505 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S505 | '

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
R=((20.0,26.95),(65.2,72.5),(28.72,32.1))
old=[o for o in S.objects if not o.name.startswith(P)]
wall=bvh([o for o in old if o.name.startswith('S89 | north low interior lining')],R)
floor=bvh([o for o in old if o.name.startswith(('S89 | north wing continuous floor','S89 | guest bedroom and study floor border'))],R)
olditems=bvh([o for o in old if o.name.startswith(('S89 | guest bed ','S89 | guest study','S455 |','S293 |','S493 |','S89 | window 1 sill'))],R)
def build():
 C=bpy.data.collections.new(P+'Guest sea window | shellstone travel settle');S.collection.children.link(C);M=[]
 for n,c,r,me in [('Cream shellstone',(.581,.516,.399),.85,0),('Carved sharp moulding',(.657,.572,.438),.75,0),('Dark lime mortar',(.396,.349,.268),.91,0),('Brown waxed oak',(.315,.175,.081),.66,0),('Chamfered end grain',(.416,.244,.11),.64,0),('Deep verdigris glaze',(.105,.302,.283),.39,0),('Light flax edging',(.647,.548,.344),.92,0),('Storm green woven cushion',(.215,.399,.372),.92,0),('Indigo flax line',(.105,.226,.278),.93,0),('Lime tracer',(.522,.455,.35),.82,0)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;s.inputs['Metallic'].default_value=me;M.append(m)
 def ob(n,V,F,K):
  n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F);m.update()
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();o=bpy.data.objects.new(n,m);C.objects.link(o)
 def box(V,F,K,a,b,y,Y,z,Z,k,bev=.009,edge=None):
  n=len(V);r=min(.046,(b-a)*.23,(Y-y)*.23);S=[(a+r,y),(b-r,y),(b,y+r),(b,Y-r),(b-r,Y),(a+r,Y),(a,Y-r),(a,y+r)]
  q=min(bev,(Z-z)*.28)
  for i,h in enumerate((z,z+q,Z-q,Z)):
   f=1 if i in (1,2) else .96
   for x,v in S:V.append(((a+b)/2+f*(x-(a+b)/2),(y+Y)/2+f*(v-(y+Y)/2),h))
  F.append(tuple(n+i for i in range(8)));K.append(k)
  for j in range(3):
   for i in range(8):
    h=n+8*j+i;t=n+8*j+(i+1)%8;F.append((h,t,t+8,h+8));K.append(edge if edge is not None and j!=1 else k)
  F.append(tuple(n+24+i for i in range(8)));K.append(k)
 V,F,K=[],[],[]
 # The narrow wall band joins the old facing; there is no new obstacle outside the settle footprint.
 box(V,F,K,22.062,23.938,69.515,69.577,28.984,29.88,2)
 box(V,F,K,22.086,23.914,69.040,69.571,28.982,29.075,2)
 box(V,F,K,22.077,23.923,69.015,69.572,29.064,29.109,0,edge=1)
 for a,b in [(22.078,22.229),(22.924,23.076),(23.771,23.923)]:
  for j,(z,Z) in enumerate(((29.106,29.248),(29.248,29.386),(29.386,29.477))):
   box(V,F,K,a+.007*(j==1),b-.007*(j==1),69.071+.012*(j==1),69.569,z,Z,0,edge=1)
 box(V,F,K,22.052,23.948,68.995,69.579,29.458,29.520,0,edge=1)
 ob('Shellstone bed and twin open bays',V,F,K)
 V,F,K=[],[],[]
 for (a,b) in [(22.225,22.927),(23.073,23.775)]:
  box(V,F,K,a,b,69.103,69.548,29.126,29.161,3,edge=4)
  box(V,F,K,a+.016,b-.016,69.077,69.145,29.142,29.178,4)
 box(V,F,K,22.052,23.948,68.993,69.569,29.521,29.566,3,edge=4)
 box(V,F,K,22.14,23.86,69.533,69.578,29.615,29.880,0,edge=1)
 box(V,F,K,22.151,23.849,69.513,69.553,29.842,29.868,5,edge=1)
 ob('Oak seat and stone wall fillet',V,F,K)
 V,F,K=[],[],[]
 # Two stuffed pads, slightly crowned, with a flax welt below the striped end bands.
 for a,b in [(22.14,22.973),(23.027,23.86)]:
  x0=(a+b)/2;y0=69.303; rx=(b-a)/2;ry=.190;n=len(V);N=80
  for j,(s,z) in enumerate(((.91,29.559),(.998,29.578),(1.0,29.593),(.979,29.617),(.83,29.641),(.36,29.649))):
   for i in range(N):
    p=2*pi*i/N;u=cos(p);v=sin(p);X=s*rx*(abs(u)**.28)*(1 if u>=0 else -1);Y=s*ry*(abs(v)**.38)*(1 if v>=0 else -1)
    V.append((x0+X,y0+Y,z+.0018*sin(p*10+j*.38)*(s**2)))
  F.append(tuple(n+i for i in range(N)));K.append(7)
  for j in range(5):
   for i in range(N):
    r=n+j*N+i;t=n+j*N+(i+1)%N;F.append((r,t,t+N,r+N))
    p=2*pi*(i+.5)/N
    K.append(6 if j==1 else 8 if j>=2 and (.75<abs(cos(p))<.99) else 7)
  F.append(tuple(n+5*N+i for i in range(N)));K.append(7)
 ob('Paired green flax seat pads',V,F,K)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==3
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 22.048<x<23.953 and 68.989<y<69.585 and 28.977<z<29.884,(o.name,tuple(v.co))
 H=bvh(obs,R)
 feet=walljoin=bays=route=window=stock=0
 for i in range(44):
  x=22.129+i*.0402
  for y in (69.125,69.291,69.478):
   p=floor((x,y,29.1),(0,0,-1),.15);q=H((x,y,28.96),(0,0,1),.10)
   assert p and q and q[0][2]<p[0][2],(x,y,p,q);feet+=1
  for z in (29.193,29.312,29.663,29.81):
   p=wall((x,69.45,z),(0,1,0),.13);q=H((x,69.603,z),(0,-1,0),.061)
   assert p and q and q[0][1]>p[0][1],(x,z,p,q);walljoin+=1
 for a,b in [(22.30,22.86),(23.145,23.70)]:
  for i in range(20):
   x=a+(b-a)*i/19
   for z in (29.196,29.265,29.329,29.408):
    assert not H((x,68.960,z),(0,1,0),.52),(x,z);bays+=1
 for i in range(42):
  x=21.8+i*.059
  for j in range(35):
   y=68.197+j*.022
   assert not H((x,y,31),(0,0,-1),2.07),(x,y);route+=1
 for i in range(23):
  for j in range(14):
   x=21.95+i*.094;z=30.075+j*.101
   assert not H((x,68.23,z),(0,1,0),3.72),(x,z)
   window+=1
 for i in range(44):
  for j in range(10):
   x=22.06+i*.0436;y=69.006+j*.052
   assert not olditems((x,y,29.882),(0,0,-1),.893),(x,y)
   stock+=1
 return dict(stage='S505',usable_open_boot_bays=2,window_settle_width_m=1.896,clear_strip_behind_screen_m=.86,floor_bearing_probes=feet,wall_join_probes=walljoin,open_storage_probes=bays,protected_access_probes=route,window_mouth_clear_probes=window,old_furniture_clear_probes=stock,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S505 Guest sea-window settle']='Fitted shellstone window seat with waxed oak cap, paired flax pads and two open lower travel shelves; keeps window opening, privacy screen and guest desk and bed intact.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
