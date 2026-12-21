"""S529 crosshall threshold geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S529 | '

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
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);verify='verify' in args
R=((23.8,25.8),(52.45,54.65),(28.93,31.51))
X=(24.057,25.543)
Y=(53.393,53.525,53.646,53.761,53.902,54.044,54.175,54.306)
heights=(29.00755,29.0145,29.017,29.015,29.012,29.0095,29.0062,28.99955)
ui=(0,.009,.039,.084,.098,.198,.368,.50,.632,.802,.902,.916,.961,.991,1.)
colors=((.263,.300,.293),(.334,.374,.364),(.289,.335,.336),(.366,.405,.381),(.53,.472,.33),(.174,.211,.210),(.49,.498,.427),(.242,.278,.275),(.392,.399,.350))
names=('rain-dark slate','scrubbed tide slate','blue-grey slate','pale dressed slate','pale ochre inset','incised shaded seam','shell-lime side rail','edge bevel','central chevron notch')
def build():
 c=bpy.data.collections.new(P+'Crosshall working threshold');S.collection.children.link(c)
 mats=[]
 for n,col in zip(names,colors):
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.roughness=.86;m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF')
  if bs:bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.86
  mats.append(m)
 v=[]; f=[];mi=[]
 def fs(a,b,c,d,m):
  f.append((a,b,c,d));mi.append(m)
 # Lapped, tapered bed. One connected slab mesh with a seven-course worked surface.
 ys=[]
 for j in range(len(Y)-1):
  dy=Y[j+1]-Y[j]
  for u in (0,.018,.975):
   ys.append((Y[j]+u*dy,heights[j]+u*(heights[j+1]-heights[j]),j,u))
 ys.append((Y[-1],heights[-1],6,1.))
 ni=len(ui);nj=len(ys);N=ni*nj
 for k in range(2):
  for j,(y,z,course,u) in enumerate(ys):
   for i,t in enumerate(ui):
    # Long converging side strips and limited end-grain waviness are cut into the surface, not raised.
    zz=z-(.0024 if i in (0,ni-1) else 0)-(.0007 if u==0 and j not in (0,nj-1) else 0)
    v.append((X[0]+t*(X[1]-X[0]),y+(.028*(1-abs(2*t-1)) if j not in (0,nj-1) else 0),zz if k==0 else 28.964))
 for j in range(nj-1):
  cr=ys[j][2]
  for i in range(ni-1):
   a=j*ni+i;b=a+1;c0=b+ni;d=a+ni
   if i in (0,ni-2):m=7
   elif i in (1,ni-3):m=6
   elif i in (3,ni-5):m=4 if 1<=cr<=5 else 0
   elif j%3 in (0,2) and j not in (0,nj-2):m=5
   elif i in (6,7) and cr in (2,4) and j%3==1:m=8
   else:m=(1,3,1,2,0,2,3)[cr] if i not in (2,ni-4) else 0
   fs(a,b,c0,d,m);fs(d+N,c0+N,b+N,a+N,7)
 for j in range(nj-1):
  i=j*ni; q=i+ni
  fs(i,q,q+N,i+N,7);i+=ni-1;q+=ni-1;fs(q,i,i+N,q+N,7)
 for i in range(ni-1):
  fs(i+1,i,i+N,i+1+N,7);n=(nj-1)*ni+i
  fs(n,n+1,n+1+N,n+N,7)
 mesh=bpy.data.meshes.new(P+'Fitted slab seven courses');mesh.from_pydata(v,[],f);mesh.update()
 o=bpy.data.objects.new(P+'Splayed scrubbed-slate cart crossing',mesh);c.objects.link(o)
 for m in mats:mesh.materials.append(m)
 for poly,i in zip(mesh.polygons,mi):poly.material_index=i
 o['Use']='Static dressed surface over the existing 8 mm floor-level break. No cart or rolling simulation.'
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==1
 o=obs[0];bm=bmesh.new();bm.from_mesh(o.data)
 assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>.02
 bm.free()
 E=bvh([o for o in S.objects if not o.name.startswith(P)],R); T=bvh(obs,R)
 floor=0;seated=0;clear=0;lift=0
 for i in range(27):
  x=X[0]+(.012+.976*i/26)*(X[1]-X[0])
  for j in range(42):
   y=Y[0]+(.005+.99*j/41)*(Y[-1]-Y[0])
   a=E((x,y,29.12),(0,0,-1),.18); b=T((x,y,29.12),(0,0,-1),.18)
   assert a and b and a[1].startswith('S89 |') and abs(a[0][2]-29)<.009,(x,y,a,b)
   h=b[0][2]-a[0][2];assert -.004<h<.019,(x,y,h)
   lift=max(lift,h);floor+=1
   low=T((x,y,28.95),(0,0,1),.10)
   assert low and low[0][2]<a[0][2]-.025
   seated+=1
 for i in range(25):
  x=24.076+1.448*i/24
  for z in (29.036,29.24,29.56,30.03,30.63,31.12,31.29):
   assert not E((x,52.53,z),(0,1,0),1.84),(x,z,E((x,52.53,z),(0,1,0),1.84))
   assert not T((x,52.53,z),(0,1,0),1.84)
   clear+=1
 for x in (23.91,25.70):
  for j in range(15):
   y=53.40+j*.06
   assert not T((x,y,29.8),(0,0,-1),.95)
 return dict(stage='S529',closed_fitted_meshes=1,clear_opening_width_m=1.448,checked_headroom_m=2.29,existing_floor_contact_probes=floor,seated_underside_probes=seated,unobstructed_through_opening_probes=clear,maximum_overlay_above_old_floor_m=round(lift,5),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
