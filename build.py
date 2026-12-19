"""S489 domestic dispatch stone canopy and ceramic signs."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S489 | '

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
R=((26.4,31.17),(52.84,53.77),(29,32.08))
old=[o for o in S.objects if not o.name.startswith(P)]
wall=bvh([o for o in old if o.name=='S89 | south rooms crosshall wall end'],R)
XA=(26.55,27.99,29.51,31.066); X=(27.27,28.75,30.27)
def build():
 C=bpy.data.collections.new(P+'Refectory dispatch | stone head and ceramic signs');S.collection.children.link(C);M=[]
 for n,c in [('Shell-lime dressed ashlar',(.575,.499,.371)),('Bevel cream',(.678,.599,.467)),('Gray-blue recessed cover',(.325,.424,.424)),('Marine green enamel',(.206,.417,.365)),('Light cream clay',(.733,.682,.524)),('Oxidized copper',(.557,.364,.202)),('Deep shadow seam',(.242,.260,.218))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.43 if n.endswith('enamel') else .77;M.append(m)
 def obj(n,V,F,K):
  n=P+n;me=bpy.data.meshes.new(n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free();o=bpy.data.objects.new(n,me);C.objects.link(o)
 def prism(n,A,y0,y1,j,k=None,axis='y'):
  L=len(A);V=[(u,y,v) if axis=='y' else (y,u,v) for y in (y0,y1) for u,v in A]
  F=[tuple(range(L-1,-1,-1)),tuple(range(L,2*L))]+[(i,(i+1)%L,(i+1)%L+L,i+L) for i in range(L)]
  obj(n,V,F,[j,j]+[j if k is None else k]*L)
 def rect(n,x0,x1,z0,z1,y0,y1,j,k=None,r=.019):
  A=[(x0+r,z0),(x1-r,z0),(x1,z0+r),(x1,z1-r),(x1-r,z1),(x0+r,z1),(x0,z1-r),(x0,z0+r)]
  prism(n,A,y0,y1,j,k)
 rect('Continuous stone header bedding',26.512,31.104,31.426,31.942,53.383,53.719,0,1)
 rect('Continuous cut shoulder of cornice',26.485,31.125,31.877,31.984,53.265,53.715,1,0)
 rect('Under-cut lower cornice edge',26.503,31.107,31.471,31.543,53.287,53.418,1,0)
 rect('Lower shallow shadow line',26.536,31.074,31.533,31.558,53.285,53.394,6,6,.007)
 rect('Upper continuous glazed seam',26.518,31.091,31.852,31.885,53.302,53.424,3,5,.006)
 for i,x in enumerate(XA):
  A=[(53.242,31.511),(53.273,31.563),(53.455,31.589),(53.691,31.561),(53.711,31.498),(53.696,31.393),(53.505,31.385),(53.448,31.419),(53.363,31.431),(53.319,31.485)]
  prism(f'Side corbel seat {i}',A,x-.056,x+.056,0,1,'x')
  rect(f'Beveled upright with inlay seat {i}',x-.060,x+.060,31.532,31.882,53.31,53.401,0,1)
  prism(f'Inlaid bronze upright notch {i}',[(x-.017,31.718),(x,31.676),(x+.017,31.718),(x,31.760)],53.304,53.316,5)
 def stroke(n,pts,w,dep,j):
  for s,((a,b),(c,d)) in enumerate(zip(pts,pts[1:])):
   L=((c-a)**2+(d-b)**2)**.5;u=-(d-b)/L*w;v=(c-a)/L*w
   prism(n+' '+str(s),[(a+u,b+v),(c+u,d+v),(c-u,d-v),(a-u,b-v)],dep,dep+.009,j)
 for i,(x,x0,x1) in enumerate(zip(X,XA,XA[1:])):
  rect(f'Framed ashlar panel {i}',x0+.09,x1-.088,31.566,31.843,53.352,53.395,2,1)
  rect(f'Fitted enamel sign field {i}',x-.218,x+.218,31.593,31.813,53.321,53.36,3,5,.030)
  z=31.704
  if i==0:
   for d in (-.034,.026):
    stroke('Stacked bowl relief',[(x-.105,z+d+.027),(x-.073,z+d-.009),(x-.037,z+d-.025),(x+.037,z+d-.025),(x+.073,z+d-.009),(x+.105,z+d+.027)],.008,53.305,4)
  elif i==1:
   for d in (-.025,.027):
    stroke('Wave relief',[(x+u*.030,z+d+.018*sin(u*1.1)) for u in range(-4,5)],.007,53.305,4)
  else:
   stroke('Grain center stem',[(x,z-.078),(x,z+.076)],.007,53.306,4)
   for q in range(3):
    for s in (-1,1):
     b=z-.049+.047*q
     prism(f'Barley kernel {q}-{s}',[(x,b),(x+s*.032,b+.007),(x+s*.053,b+.032),(x+s*.024,b+.029)],53.304,53.316,4,5)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)]; assert len(obs)==56,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 26.47<x<31.14 and 53.23<y<53.726 and 31.381<z<31.990,(o.name,tuple(v.co))
 h=bvh(obs,R);a=b=0
 for i in range(73):
  x=26.54+.062*i
  for z in (31.60,31.72,31.83,31.91):
   p=wall((x,53.05,z),(0,1,0),.71); k=h((x,53.05,z),(0,1,0),.71)
   assert p and k and abs(p[0][1]-53.7)<.003 and k[0][1]<p[0][1],(x,z,p,k);a+=1
 for xx in X:
  for i in range(25):
   x=xx-.45+.0375*i
   for j in range(23):
    z=29.947+j*.062
    assert not h((x,52.88,z),(0,1,0),.85),(x,z);b+=1
 return dict(stage='S489',three_service_bays=3,closed_meshes=len(obs),old_wall_bearing_rays=a,clear_service_bay_rays=b,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S489 Refectory dispatch canopy']='One continuous carved stone head unifies existing service bays. Three inset ceramic motifs distinguish them without occupying the worktop or restricting the existing openings.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
