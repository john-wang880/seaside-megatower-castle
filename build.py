"""S519 Atlas Hall threshold paving."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S519 | '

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
from math import cos,sin,pi
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((25.58,27.57),(57.96,60.02),(39.65,42.85))
old=[o for o in S.objects if not o.name.startswith(P)]
floor=bvh([o for o in old if o.name in ('S90 | upper threshold platform','S90 | upper hall limestone floor')],R)
earlier_marks=bvh([o for o in old if o.name.startswith(('S165 |','S307 |'))],R)
def build():
 C=bpy.data.collections.new(P+'Atlas Hall | stair threshold paving');S.collection.children.link(C)
 M=[]
 for n,c,r in [('Shell-lime pale paving',(.627,.574,.456),.78),('Bevel and subtle shell grain',(.705,.653,.527),.69),('Blue grey tidal slate',(.285,.388,.408),.77),('Dark green mineral edge',(.183,.347,.321),.75),('Fine cast bronze',(.476,.347,.189),.45),('Warm limestone cuts',(.560,.503,.381),.79),('Deep stone bedding',(.326,.317,.268),.87)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
  if 'bronze' in n:p.inputs['Metallic'].default_value=.56
  M.append(m)
 def prism(n,A,z0,z1,j,k=None):
  N=len(A);V=[(x,y,z) for z in (z0,z1) for x,y in A]
  F=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
  name=P+n;me=bpy.data.meshes.new(name);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p in me.polygons:p.material_index=j if p.index<2 or k is None else k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();C.objects.link(bpy.data.objects.new(name,me))
 def rect(n,a,b,c,d,z0,z1,j,k=None,r=.005):
  prism(n,[(a+r,c),(b-r,c),(b,c+r),(b,d-r),(b-r,d),(a+r,d),(a,d-r),(a,c+r)],z0,z1,j,k)
 def X(x,w):return x+w
 def line(n,pts,w,j):
  for u,((a,b),(c,d)) in enumerate(zip(pts,pts[1:])):
   L=((c-a)**2+(d-b)**2)**.5;px=-(d-b)/L*w;py=(c-a)/L*w
   prism(n+str(u),[(a+px,b+py),(c+px,d+py),(c-px,d-py),(a-px,b-py)],40.002,40.006,j)
 # Continuous bedding seats both sides of the older structural floor join.
 rect('Shallow continuous bedding',25.640,26.580,58.080,59.920,39.979,40.001,6,6,.011)
 for i,(a,b) in enumerate(((25.645,25.768),(26.451,26.575))):
  for j in range(7):
   y=58.087+j*.261
   rect(f'Dressed transverse landing header {i}-{j}',a,b,y,y+.254,39.987,40.004,0 if (i+j)%3 else 5,1)
 for i,(a,b) in enumerate(((58.087,58.160),(59.840,59.913))):
  rect(f'Continuous green shoulder edge {i}',25.768,26.451,a,b,39.992,40.004,3,1)
  y=58.170 if i==0 else 59.818
  rect(f'Burnished side rule {i}',25.778,26.441,y,y+.012,39.996,40.005,4,1,.002)
 for i,(a,b) in enumerate(((25.774,25.996),(26.002,26.222),(26.228,26.445))):
  for j in range(6):
   v=58.190+j*.270
   rect(f'Slate wearing course {i}-{j}',a,b,v,v+.262,39.990,40.003,2 if (i+j)%4 else 3,3,.005)
 # Echo the shell compass already present in the hall. Neither neighboring floor field is covered.
 for k,y in enumerate((58.547,59.000,59.453)):
  q=1 if k==1 else .86
  a=25.926;x=a+.25*q
  prism(f'Cream tidal chevron {k}',[(a,y-.127*q),(x,y),(a,y+.127*q),(a+.069*q,y+.127*q),(x+.094*q,y),(a+.069*q,y-.127*q)],40.002,40.006,1,4)
  for side in (-1,1):
   w=y+.132*side*q
   line(f'Narrow shell guide {k}-{side}-',[(26.216,w),(26.288,w-.028*side),(26.332,w-.076*side)],.007,4)
 for x in (25.719,26.509):
  for y in (58.373,58.984,59.595):
   q=.018;r=.046
   prism(f'Honed shoulder lozenge {x}:{y}',[(x-q,y),(x,y-r),(x+q,y),(x,y+r)],40.001,40.005,5)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==58,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co
   assert 25.632<x<26.591 and 58.07<y<59.93 and 39.973<z<40.007,(o.name,tuple(v.co))
 H=bvh(obs,R);seats=clear=0
 for i in range(37):
  x=25.654+.025*i
  for j in range(63):
   y=58.094+.029*j
   a=floor((x,y,40.07),(0,0,-1),.33); b=H((x,y,40.07),(0,0,-1),.33)
   assert a and b and abs(a[0][2]-40.0)<.001 and 40.0009<b[0][2]<40.0061,(x,y,a,b)
   assert not earlier_marks((x,y,40.15),(0,0,-1),.22),(x,y)
   assert not H((x,y,40.019),(0,0,1),2.56),(x,y)
   seats+=1
 for i in range(19):
  for j in range(21):
   x=26.606+i*.045;y=58.46+j*.060
   assert not H((x,y,40.07),(0,0,-1),.12),(x,y);clear+=1
 return dict(stage='S519',closed_meshes=len(obs),floor_bearing_and_clear_walking_plane_probes=seats,existing_atlas_inlay_clearance_rays=clear,max_raised_detail_m=.006,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S519 Atlas Hall threshold paving']='Low-relief dressed slate landing leads from the west stair into the Atlas Hall; compass, entrance jambs and clear walking area preserved.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
