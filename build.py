"""S473 fitted refectory joinery."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S473 | '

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
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);verify=len(args)>1
bounds=((31.30,31.77),(51.53,53.11),(29.19,29.57)); bays=((51.706,52.229),(52.396,52.936))
def build():
 c=bpy.data.collections.new(P+'Refectory linen drawers | S395 lower bays');S.collection.children.link(c)
 colors=[('Smoked oak end grain',(.234,.122,.061)),('Quartered honey oak',(.452,.262,.119)),('Dark sealed oak',(.143,.067,.034)),('Green-black bronze',(.145,.227,.173)),('Brass rivet and lozenge',(.537,.333,.132)),('Sea-glass enamel',(.092,.311,.276))]
 mats=[]
 for n,col in colors:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.metallic=.55 if 'bronze' in n or 'Brass' in n else .02;m.roughness=.48;m.use_nodes=True
  node=m.node_tree.nodes.get("Principled BSDF");node.inputs["Base Color"].default_value=(*col,1);node.inputs["Metallic"].default_value=m.metallic;node.inputs["Roughness"].default_value=m.roughness;mats.append(m)
 def prism(n,a,b,ring,m):
  k=len(ring);me=bpy.data.meshes.new(P+n);me.from_pydata([(x,y,z) for x in (a,b) for y,z in ring],[],[tuple(range(k)),tuple(range(k,k*2))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)])
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
  o=bpy.data.objects.new(P+n,me);c.objects.link(o);o.data.materials.append(mats[m])
 def panel(n,a,b,y,Y,z,Z,m,ch=0):
  if ch: ring=[(y+ch,z),(Y-ch,z),(Y,z+ch),(Y,Z-ch),(Y-ch,Z),(y+ch,Z),(y,Z-ch),(y,z+ch)]
  else:ring=[(y,z),(Y,z),(Y,Z),(y,Z)]
  prism(n,a,b,ring,m)
 for i,(a,b) in enumerate(bays):
  def obj(n,x,X,y,Y,z,Z,m,ch=0):panel(f'{i+1} {n}',x,X,y,Y,z,Z,m,ch)
  z=29.233;c0=(a+b)/2
  for q in (a+.039,b-.067):obj('oak slip runner',31.421,31.709,q,q+.028,z,z+.022,2)
  obj('linen drawer bottom',31.396,31.708,a+.018,b-.018,z+.02,z+.039,0)
  for q in (a+.014,b-.033):obj('drawer side',31.397,31.708,q,q+.019,z+.037,z+.224,0)
  obj('joined rear wall',31.688,31.711,a+.029,b-.029,z+.035,z+.23,0)
  obj('scribed oak front',31.382,31.423,a,b,z+.020,z+.271,0,.014)
  obj('beveled raised central panel',31.363,31.386,a+.015,b-.015,z+.040,z+.250,1,.013)
  for t in (.057,.233):obj('fine dark edge bead',31.359,31.368,a+.034,b-.034,z+t,z+t+.004,2,.001)
  obj('bronze recessed pull field',31.355,31.367,c0-.072,c0+.072,z+.107,z+.182,3,.012)
  for f in (-1,1):
   q=c0+f*.056
   obj('cast pull shoe',31.344,31.357,q-.007,q+.007,z+.123,z+.165,4,.004)
   q=c0+f*.148
   for d,r,m in ((.023,.014,4),(.014,.009,5)):
    prism(f'{i+1} tide lozenge {f} {m}',31.349 if m==5 else 31.352,31.365,[(q-d,z+.145),(q,z+.145-r),(q+d,z+.145),(q,z+.145+r)],m)
  obj('smooth forged hand grip',31.337,31.348,c0-.062,c0+.062,z+.137,z+.151,3,.005)

def qa():
 obs=[o for o in S.objects if o.name.startswith(P)]; assert len(obs)==36,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>1e-10,o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co
   assert 31.336<x<31.715 and 51.704<y<52.937 and 29.231<z<29.505
 new=bvh(obs,bounds);old=bvh([o for o in S.objects if o.name.startswith('S395 |')],bounds)
 ng=0;clear=0
 for a,b in bays:
  for q in (a+.046,b-.05):
   for i in range(20):
    x=31.448+i*.012
    h=old((x,q,29.245),(0,0,-1),.06);j=new((x,q,29.20),(0,0,1),.055)
    assert h and j and abs(h[0][2]-29.235)<.002 and j[0][2]<h[0][2],(h,j);ng+=1
  for i in range(20):
   y=a+(b-a)*(i+.4)/20
   for z in (29.509,29.516,29.523,29.55,29.58,29.64,29.76):
    assert not new((31.29,y,z),(1,0,0),.448);clear+=1
   for z in (29.25,29.36,29.48):
    assert not new((31.18,y,z),(1,0,0),.156);clear+=1
 return dict(stage='S473',drawer_sets=2,closed_joinery_parts=len(obs),shelf_runner_seating_probes=ng,clear_shelf_and_passing_probes=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S473 Refectory linen drawers']='Two scribed smoked-oak linen drawers with tide lozenges and bronze pulls slot into the bottom S395 bays; plates, hot trays and all routes remain clear.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
