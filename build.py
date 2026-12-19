"""S481 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S481 | '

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
R=((7.2,15.0),(53.52,56.8),(28.98,32.22))
old=[o for o in S.objects if not o.name.startswith(P)]
walls=bvh([o for o in old if o.name.startswith(('S89 | south rooms crosshall wall pier','S89 | north rooms crosshall wall pier'))],R)
def arch(t):
 y=55.15+1.178*t
 z=31.555+.480*(max(0,1-abs(t)**1.88))**.59
 return y,z
def build():
 C=bpy.data.collections.new(P+'Private wing | three coved bays');S.collection.children.link(C)
 M=[]
 for nm,c,r,m in [('Cream limestone',(.541,.466,.344),.78,0),('Shell-lime cove plaster',(.529,.529,.422),.89,0),('Amber shell bedding',(.613,.513,.328),.74,0),('Patinated teal glaze',(.103,.287,.283),.4,0),('Warm shadow mortar',(.379,.331,.264),.92,0),('Light honey stone',(.561,.429,.265),.80,0)]:
  a=bpy.data.materials.new(P+nm);a.diffuse_color=(*c,1);a.use_nodes=True;s=a.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;s.inputs['Metallic'].default_value=m;M.append(a)
 def ob(n,V,F,K):
  n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for p,k in zip(m.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(n,m);C.objects.link(o)
 def strip(n,a,b,ts,lo,hi,mat):
  L=len(ts);V=[];F=[];K=[]
  for x in (a,b):
   V += [(x,y,z+off) for off in (lo,hi) for y,z in map(arch,ts)]
  for i in range(L-1):
   j=i+1;F.extend([(i,j,j+2*L,i+2*L),(i+L,i+3*L,j+3*L,j+L),(i,i+L,j+L,j),(i+2*L,j+2*L,j+3*L,i+3*L)]);K.extend([mat,4 if mat==1 else mat,mat,mat])
  for i in (0,L-1):F.append((i,i+2*L,i+3*L,i+L));K.append(mat)
  ob(n,V,F,K)
 def block(n,a,b,y,Y,z,Z,k):
  V=[(x,v,u) for u in (z,Z) for v in (y,Y) for x in (a,b)]
  ob(n,V,[(0,2,3,1),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6)],[k]*6)
 X=(8.62,9.61,10.60,11.59);T=[-cos(pi*i/64) for i in range(65)]
 for i in range(3):
  strip(f'Coved shell-lime infill bay {i+1}',X[i]+.041,X[i+1]-.041,T,0,.057,1)
 for i,x in enumerate(X):
  strip(f'Continuous bedding rib {i+1}',x-.092,x+.092,T,-.018,.059,4)
  for j in range(17):
   u=(j+.012)*pi/17;v=(j+.988)*pi/17
   t=[-cos(u+(v-u)*i/6) for i in range(7)]
   strip(f'Hand-cut rib {i+1} voussoir {j+1}',x-.098,x+.098,t,-(.100 if j!=8 else .130),-.008,(3 if j in (4,8,12) else (2 if j%4==2 else 0)))
  for side,(y,Y) in enumerate(((53.967,54.135),(56.165,56.333))):
   block(f'Wall keyed springer {i}-{side}',x-.159,x+.159,y,Y,31.404,31.595,0)
   inset=(y+.018,Y-.012) if not side else (y+.012,Y-.018)
   block(f'Bronze green tile stop {i}-{side}',x-.116,x+.116,*inset,31.390,31.419,3)
   less=(y,Y-.010) if not side else (y+.010,Y)
   block(f'Bevel bearing ledge {i}-{side}',x-.183,x+.183,*less,31.456,31.492,5)
 for j,(y,Y) in enumerate(((53.982,54.077),(56.223,56.318))):
  block(f'Continuous shellstone spring course {j+1}',8.515,11.7,y,Y,31.524,31.568,0)
  block(f'Low bronze green spring fillet {j+1}',8.528,11.688,y+(.024 if j else .050),Y-(.050 if j else .024),31.507,31.53,3)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==103,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 8.43<x<11.78 and 53.94<y<56.36 and 31.38<z<32.11,tuple(v.co)
 H=bvh(obs,R);bearing=crest=clear=0
 for i in range(75):
  x=8.54+i*.042
  for y,d in [(54.140,-1),(56.160,1)]:
   a=walls((x,y,31.548),(0,d,0),.3);b=H((x,y,31.548),(0,d,0),.3)
   assert a and b and abs(a[0][1]-(54.0 if d<0 else 56.3))<.002 and abs(a[0][1]-b[0][1])<.17,(x,y,a,b);bearing+=1
  for j in range(17):
   y=54.06+j*.135
   assert not H((x,y,29.015),(0,0,1),2.36),(x,y);clear+=1
  at=H((x,55.15,30.3),(0,0,1),1.8)
  assert at and at[0][2]>=31.90,(x,at);crest+=1
 for k in range(31):
  y=54.05+k*.071
  for j in range(10):
   z=29.10+j*.235;assert not H((7.28,y,z),(1,0,0),4.9);clear+=1
 for k in range(27):
  x=12.015+.059*k
  for y,d in ((54.1,-1),(56.2,1)):
   for j in range(10):
    assert not H((x,y,29.05+j*.246),(0,d,0),.56);clear+=1
 return dict(stage='S481',coved_bays=3,arch_ribs=4,closed_masonry_units=len(obs),wall_seating_probes=bearing,clear_passage_door_probes=clear,centerline_min_height_m=2.90,centerline_probes=crest,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S481 West crosshall coved threshold']='Three shell-lime bays on four transverse shallow stone ribs mark the turn into the residential crosshall; paired teal ceramic stops, existing private doors and approach unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
