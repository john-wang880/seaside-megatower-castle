"""S533 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S533 | '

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
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);verify='verify' in args
R=((23.10,27.02),(65.0,68.94),(28.78,32.09))
old=[o for o in S.objects if not o.name.startswith(P)]
E=bvh(old,R)
G=bvh([o for o in old if o.name.startswith(('S89 | north wing continuous floor','S89 | guest bedroom and study floor border'))],R)
B=bvh([o for o in old if o.name.startswith('S89 | guest bed')],R)
colors=[('waxed dark oak',(.304,.169,.082)),('quartered warm edge',(.411,.251,.110)),('shellstone shoes',(.530,.474,.373)),('deep indigo spun flax',(.092,.188,.253)),('sunlit woven teal',(.157,.337,.365)),('light amber selvage',(.637,.481,.245)),('muted inside cloth',(.133,.243,.261)),('weathered bronze bands',(.422,.287,.128)),('canvas pearl thread',(.535,.497,.368))]
X=24.8
def build():
 c=bpy.data.collections.new(P+'Fitted night canopy for the S89 guest bed');S.collection.children.link(c);mat=[]
 for n,col in colors:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.88 if 'flax' in n or 'cloth' in n else .74
  mat.append(m)
 def mesh(label,q):
  V,F,K=q;n=P+label;d=bpy.data.meshes.new(n);d.from_pydata(V,[],F);d.update()
  for m in mat:d.materials.append(m)
  for p,k in zip(d.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  o=bpy.data.objects.new(n,d);c.objects.link(o)
 def sweep(q,s,paint):
  V,F,K=q;off=len(V);m=len(s[0]);n=len(s)
  V.extend(sum(s,[]));F.append(tuple(off+j for j in reversed(range(m))));K.append(paint(0,0))
  for i in range(n-1):
   for j in range(m):
    a=off+i*m+j;b=off+i*m+(j+1)%m
    F.append((a,b,b+m,a+m));K.append(paint(i,j))
  F.append(tuple(off+(n-1)*m+j for j in range(m)));K.append(paint(n-2,0))
 def rect(x,y,z,a,b):
  v=min(a,b)*.29
  return [(x+u,y+w,z) for u,w in [(-a+v,-b),(a-v,-b),(a,-b+v),(a,b-v),(a-v,b),(-a+v,b),(-a,b-v),(-a,-b+v)]]
 q=[[],[],[]]
 for x in (24.028,25.572):
  zs=[(28.986,.136,.139),(29.039,.136,.139),(29.109,.118,.116),(29.141,.106,.096),(29.166,.089,.082),(29.198,.075,.072),(29.31,.062,.062),(30.08,.052,.053),(30.46,.058,.06),(30.72,.068,.069),(30.762,.076,.077),(30.81,.074,.074),(30.86,.057,.058),(31.40,.061,.062),(31.464,.104,.090),(31.515,.098,.090)]
  sweep(q,[rect(x,67.94,z,a,b) for z,a,b in zs],lambda i,j:2 if i<3 else 7 if i in (5,10) else 1 if j%2 else 0)
  rings=[]
  for i in range(31):
   t=i/30;y=67.92-1.35*t;z=31.436-.114*t+.007*sin(pi*t)
   w=.071-.022*t;h=.067-.018*t
   rings.append([(x-w,y,z-h*.69),(x-w*.74,y,z-h),(x+w*.74,y,z-h),(x+w,y,z-h*.68),(x+w,y,z+h*.65),(x+w*.75,y,z+h),(x-w*.75,y,z+h),(x-w,y,z+h*.67)])
  sweep(q,rings,lambda i,j:1 if j in (1,3,5,7) else 0)
  # Curved braces meet the sloping side rails near their outer ends, with no foot-end posts.
  rings=[]
  for i in range(25):
   t=i/24;y=67.93-.95*t;z=30.65+.717*sin(t*pi/2)**1.25
   w=.048-.013*t;h=.046+.007*sin(pi*t)
   rings.append([(x-w,y,z-h),(x+w,y,z-h),(x+w,y,z+h),(x-w,y,z+h)])
  sweep(q,rings,lambda i,j:1 if j==0 else 0)
 for z,h in ((30.62,.068),(31.389,.093)):
  sweep(q,[[(x,y,z+d) for y,d in ((67.873,-h),(68.008,-h),(68.008,h),(67.873,h))] for x in (23.992,24.21,25.39,25.608)],lambda i,j:1 if j==1 else 0)
 mesh('Bedded carved uprights and curved half-tester arms',q)
 # Closed, pleated single cloth shell; the front edge drops slightly, not a side curtain.
 q=[[],[],[]];rr=[]
 for i in range(34):
  t=i/33;y=67.969-1.434*t;ring=[];n=52
  for j in range(n+1):
   u=-1+2*j/n;x=X+.838*u;waves=(.014*cos(11*pi*u)+.007*cos(18*pi*u+.4))*sin(pi*t*.86)
   z=31.475-.102*t+.080*(1-u*u)*sin(pi*t*.71)+waves-.108*t**12*(.73+.27*cos(5*pi*u)**2)
   ring.append((x,y+.018*sin(10*pi*u)*t**4,z))
  rr.append(ring+[(a,b,z-.007) for a,b,z in reversed(ring)])
 def textile(i,j):
  if j>=52:return 6
  if j in (1,50) or i in (30,31):return 5
  if j in (0,2,49,51) or i>=29:return 3
  if (j+2)%13==0 and 5<i<28:return 8
  return 4 if (j//5)%2 else 3
 sweep(q,rr,textile);mesh('Bound indigo and teal flax across the canopy',q)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==2
 H=bvh(obs,R);foot=shield=keep=oldclear=0;minz=99
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>.001 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
 for x0 in (24.028,25.572):
  for i in range(9):
   for j in range(9):
    x=x0+(i-4)*.022;y=67.94+(j-4)*.021
    a=G((x,y,29.27),(0,0,-1),.51);v=H((x,y,28.89),(0,0,1),.2)
    assert a and v and v[0][2]<a[0][2]-.012,(x,y,a,v)
    foot+=1
 for i in range(29):
  x=24.16+i*.045
  for j in range(21):
   y=66.60+j*.063
   a=H((x,y,30.50),(0,0,1),1.4)
   assert a and a[0][2]>=31.21,(x,y,a)
   assert not B((x,y,30.50),(0,0,1),1.45)
   assert not E((x,y,a[0][2]-.025),(0,0,1),.16),(x,y,a)
   minz=min(minz,a[0][2]);shield+=1;oldclear+=1
 for x0 in (23.52,25.92,26.49):
  for x in (x0-.135,x0,x0+.135):
   for z in (29.034,29.34,29.98,30.55,31.08):
    q=(x,65.20,z)
    assert not H(q,(0,1,0),3.36),(q,H(q,(0,1,0),3.36))
    keep+=1
 for i in range(22):
  x=24.19+.058*i
  assert not H((x,65.34,29.81),(0,1,0),2.42)
  keep+=1
 return dict(stage='S533',closed_native_mesh_groups=len(obs),floor_seating_probes=foot,continuous_canopy_sample_probes=shield,unchanged_side_and_bed_access_probes=keep,older_head_zone_clearance_probes=oldclear,lowest_covered_sample_z_m=round(minz,4),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S533 Guest bed half-tester']='Static indigo and teal head canopy above the original S89 bed, no front posts, curtains, or interaction. Side access and S455 study screen retained.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
