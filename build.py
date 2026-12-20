"""S517 bath privy rebated door."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S517 | '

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
from math import sin,cos,pi,radians,degrees
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((27.9,30.11),(62.99,64.66),(28.95,31.57))
old=[o for o in S.objects if not o.name.startswith(P)]
oldwall=bvh([o for o in old if o.name.startswith('S89 | wash privy privacy wall')],R)
KEY='S517 privacy door opening degrees'
PX,PY=28.434,63.331
def build():
 C=bpy.data.collections.new(P+'North wash privy | rebated chestnut door');S.collection.children.link(C)
 S[KEY]=92.0; S.id_properties_ui(KEY).update(min=0.0,max=92.0,soft_min=0,soft_max=92,description='0 closes the leaf; 92 parks it toward the privacy baffle.')
 pivot=bpy.data.objects.new(P+'Door swing pivot',None);pivot.location=(PX,PY,0);C.objects.link(pivot)
 fc=pivot.driver_add('rotation_euler',2);dr=fc.driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='opening';v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=S;v.targets[0].data_path='["'+KEY+'"]'
 dr.expression='opening*0.017453292519943295'
 M=[]
 for n,c,r in [('Aged chestnut',(.316,.216,.137),.67),('Honey worn arris',(.460,.336,.207),.64),('Shaded alder backing',(.221,.166,.110),.78),('Pale shell-stone threshold',(.603,.527,.403),.80),('Bronze hardware',(.452,.340,.207),.45),('Sea-green recess',(.178,.330,.299),.59),('Pale cut relief',(.587,.478,.309),.66)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
  if 'Bronze' in n:p.inputs['Metallic'].default_value=.62
  M.append(m)
 def obj(n,V,F,K,moving):
  n=P+n;me=bpy.data.meshes.new(n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
  o=bpy.data.objects.new(n,me);C.objects.link(o)
  if moving:o.parent=pivot
 def prism(n,A,y0,y1,j,k=None,moving=False):
  N=len(A);V=[(x,y,z) for y in (y0,y1) for x,z in A]
  F=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
  obj(n,V,F,[j,j]+[j if k is None else k]*N,moving)
 def rect(n,x0,x1,z0,z1,y0,y1,j,k=None,moving=False,r=.008):
  q=min((x1-x0)/3,(z1-z0)/3,r)
  A=[(x0+q,z0),(x1-q,z0),(x1,z0+q),(x1,z1-q),(x1-q,z1),(x0+q,z1),(x0,z1-q),(x0,z0+q)]
  prism(n,A,y0,y1,j,k,moving)
 def ring(n,cx,cy,Z,r,t,moving):
  V=[];F=[];K=[]
  for i in range(22):
   a=2*pi*i/22
   for j in range(9):
    b=2*pi*j/9;V.append((cx+(r+t*cos(b))*cos(a),cy+t*sin(b),Z+(r+t*cos(b))*sin(a)))
  for i in range(22):
   for j in range(9):
    a=i*9+j;b=i*9+(j+1)%9;c=(i+1)%22*9+(j+1)%9;d=(i+1)%22*9+j
    F.append((a,b,c,d));K.append(4)
  obj(n,V,F,K,moving)
 # The frame is seated within the existing ashlar jambs and never narrows the sideways passage.
 for i,(a,b) in enumerate(((28.367,28.429),(29.556,29.629))):
  rect(f'Seated jamb lining {i}',a,b,29.011,31.465,63.019,63.345,0,1)
  rect(f'Slim wall-facing edge {i}',a-.006,b+.006,29.015,31.469,62.994,63.043,1,0)
 rect('Continuous rebated head rail',28.394,29.602,31.397,31.466,63.012,63.334,0,1)
 rect('Threshold flush bed on old floor',28.404,29.595,29.003,29.018,62.991,63.318,3,3,.005)
 # Hinge side clearance is part of the radial sweep, not a second fake doorway.
 rect('Opaque chestnut boarded core',.009,1.118,29.034,31.408,-.038,.036,2,0,True)
 for k in range(7):
  a=.018+k*.157
  rect(f'Joined wide board {k}',a,a+.150,29.055,31.385,-.053,.051,0 if k%3 else 1,2,True)
 for k,c in enumerate((.059,1.066)):
  rect(f'Through stile {k}',c-.042,c+.042,29.042,31.397,-.069,.067,0,1,True)
 for k,(a,b) in enumerate(((29.074,29.238),(30.051,30.212),(31.211,31.378))):
  rect(f'Tenoned cross rail {k}',.038,1.090,a,b,-.068,.066,0,1,True)
 for side in (-1,1):
  def yf(d,t):return sorted((side*d,side*(d+t)))
  for band,(a,b) in enumerate(((29.258,30.030),(30.235,31.186))):
   l,r=.137,1.001;z=b-.205
   A=[(l+.029,a),(r-.029,a),(r,a+.035),(r,z),(r-.09,z+.102),(r-.25,z+.170),(.570,z+.190),(l+.250,z+.170),(l+.09,z+.102),(l,z),(l,a+.035)]
   f,g=yf(.051,.026);prism(f'Rebated decorative field {side}:{band}',A,f,g,2,1,True)
   mid=.569;A=[(mid+(x-mid)*.87,a+.044+(y-a)*.884) for x,y in A]
   f,g=yf(.070,.023);prism(f'Inset green relief panel {side}:{band}',A,f,g,5,1,True)
   for j in (-1,0,1):
    x=mid+j*.114;z0=(a+b)/2+.025*(j==0)
    f,g=yf(.089,.011);prism(f'Inlaid drop relief {side}:{band}:{j}',[(x,z0-.081),(x+.033,z0-.022),(x+.028,z0+.036),(x,z0+.078),(x-.028,z0+.036),(x-.033,z0-.022)],f,g,6,3,True)
  y0,y1=yf(.053,.029)
  rect(f'Bronze pull escutcheon {side}',.982,1.098,30.229,30.422,y0,y1,4,4,True,.020)
  ring(f'Bronze hand ring {side}',1.041,side*.100,30.315,.040,.009,True)
 for i,z in enumerate((29.420,30.174,31.170)):
  rect(f'Stationary hinge plate {i}',28.386,28.446,z-.035,z+.035,63.307,63.344,4,4)
  rect(f'Moving hinge strap {i}',.003,.182,z-.018,z+.018,-.060,-.040,4,4,True)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P) and o.type=='MESH'];assert len(obs)==49,len(obs)
 pivot=bpy.data.objects[P+'Door swing pivot']
 opened=S[KEY]
 def set_angle(n):
  S[KEY]=float(n);S.update_tag();bpy.context.view_layer.update()
  q=pivot.evaluated_get(bpy.context.evaluated_depsgraph_get());assert abs(degrees(q.rotation_euler.z)-n)<.001,(n,q.rotation_euler.z)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-10,o.name;b.free()
 set_angle(0)
 H=bvh(obs,R);shade=0;bound=0
 for j in range(56):
  for k in range(38):
   x=28.412+.0210*j;z=29.053+.063*k
   q=H((x,62.94,z),(0,1,0),.66);assert q,(x,z)
   shade+=1
 for x in (28.38,29.614):
  for z in (29.28,30.05,30.81,31.32):
   assert oldwall((x,62.93,z),(0,1,0),.55),(x,z)
   assert H((x,62.93,z),(0,1,0),.55),(x,z);bound+=1
 sweeps=0
 for angle in (20,37,55,73,92):
  set_angle(angle)
  dg=bpy.context.evaluated_depsgraph_get()
  for o in obs:
   if o.parent!=pivot or not o.name.endswith('boarded core'):continue
   M=o.evaluated_get(dg).matrix_world
   for v in o.data.vertices:
    x,y,z=M@v.co
    assert 28.27<x<29.55 and 63.27<y<64.49,(angle,tuple(M@v.co))
    if y<=63.30:
     assert 28.43<x<29.55,(angle,x,y)
    sweeps+=1
 set_angle(92);H=bvh(obs,R);free=0
 for j in range(44):
  for k in range(42):
   x=28.526+j*.0225;z=29.054+k*.054
   assert not H((x,62.97,z),(0,1,0),1.55),(x,z);free+=1
 assert opened==92.0
 return dict(stage='S517',closed_meshes=len(obs),modeled_privacy_door_leaves=1,closed_sightline_probes=shade,frame_masonry_seat_probes=bound,swept_core_corner_checks=sweeps,open_entry_probes=free,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S517 privacy door note']='Single chestnut leaf at the existing north bath privy opening. Scene property 0 closes, default 92 opens. Original internal sight baffle retained.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
