"""S531 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S531 | '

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
from math import sin,pi
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);verify='verify' in args
R=((77.66,83.58),(25.38,27.48),(28.67,29.20))
old=[o for o in S.objects if not o.name.startswith(P)]
E=bvh(old,R)
G=bvh([o for o in old if o.name.startswith('V010 | headland')],R)
sides=[('West',78.415,1.39,-.21,.43),('East',83.065,1.12,-.076,.324)]
U=(-1,-.9,-.76,-.59,-.43,-.31,-.20,-.08,.08,.20,.31,.43,.59,.76,.9,1,.72,-.72)
colors=[('aged blue slate',(.236,.277,.290)),('smoke slate',(.282,.319,.318)),('nelson green slate',(.305,.352,.329)),('dark cut joints',(.157,.194,.189)),('salt yellow stone',(.478,.445,.353)),('weathered shellstone edges',(.416,.419,.372)),('submerged coarse underside',(.222,.242,.219))]
def path(x,L,dx,w,t):
 return x+dx*t*t,27.018-L*t,.213+(w-.213)*(sin(pi*t/2)**1.38)
def crown(t,u):
 return 28.8047-.00385*t+(.056*sin(pi*t)**.76 if abs(u)>.64 else 0)*max(0,1-abs(abs(u)-.82)/.19)
def build():
 c=bpy.data.collections.new(P+'Paired drain apron under the east rain court');S.collection.children.link(c);mats=[]
 for n,col in colors:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.93
  mats.append(m)
 for name,x,L,dx,w in sides:
  V=[];F=[];K=[]
  tt=[0]
  for i in range(1,20):
   t=i/20;tt.extend((t-.004,t+.004))
  tt.append(1);M=len(U)
  for t in tt:
   X,Y,W=path(x,L,dx,w,t)
   for j,u in enumerate(U):
    z=28.724 if j>=16 else crown(t,u)
    if j in (0,15):z=28.787+.012*sin(pi*t)
    wav=.019*sin(4.0*pi*t+j*.78)*sin(pi*t)*abs(u)
    V.append((X+(u+wav)*W,Y,z))
  F.append(tuple(reversed(range(M))));K.append(6)
  for i in range(len(tt)-1):
   t=(tt[i]+tt[i+1])/2
   for j in range(M):
    a=i*M+j;b=i*M+(j+1)%M
    F.extend(((a,b,b+M),(a,b+M,a+M)))
    if j in (0,14,15,16,17):k=6
    elif j in (1,13):k=5
    elif j in (2,12):k=4 if 5<i<36 else 1
    elif i%2 and j not in (6,7,8):k=3
    else:k=(0,1,0,2)[(i//3+j*7)%4]
    K.extend((k,k))
  F.append(tuple(range((len(tt)-1)*M,len(tt)*M)));K.append(6)
  n=P+name+' splayed wear-stone and open fan lips'
  me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update()
  for m in mats:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  c.objects.link(bpy.data.objects.new(n,me))
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==2
 H=bvh(obs,R);wet=mount=mouth=walk=other=0
 minfall=1.
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>.045 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
 for name,x,L,dx,w in sides:
  prev=[99]*7
  for i in range(42):
   t=(i+.3)/42;X,Y,W=path(x,L,dx,w,t)
   for j in range(7):
    u=(j-3)*.12;px=X+u*W
    a=H((px,Y,29.10),(0,0,-1),.40)
    b=G((px,Y,29.10),(0,0,-1),.40)
    e=E((px,Y,29.10),(0,0,-1),.40)
    c=H((px,Y,28.69),(0,0,1),.13)
    assert a and a[1].startswith(P+name) and b and c and c[0][2]<b[0][2]-.05,(name,i,j,a,b,c)
    if e and e[1].startswith('S507 |'):
     assert a[0][2]<e[0][2]-.00014,(name,i,j,a,e)
     mouth+=1
    else:assert e and e[1].startswith('V010') and a[0][2]>b[0][2]+.00052,(name,i,j,a,b,e)
    z=a[0][2]
    assert z<prev[j],(name,i,j,z,prev[j])
    if i:minfall=min(minfall,prev[j]-z)
    wet+=1;mount+=1;prev[j]=z
  for i in range(29):
   t=(i+.5)/29;X,Y,W=path(x,L,dx,w,t)
   for j in (-.86,-.53,.53,.86):
    px=X+j*W;a=H((px,Y,29.14),(0,0,-1),.49)
    e=E((px,Y,29.14),(0,0,-1),.49)
    assert a and e and (e[1].startswith('V010') or (t<.028 and e[1].startswith('S507 |'))),(name,t,j,a,e)
    other+=1
 for y in (25.65,26.1,26.65,26.99,27.20):
  for x in [79.43+i*.082 for i in range(32)]+[83.444+i*.006 for i in range(14)]:
   assert not H((x,y,29.14),(0,0,-1),.49),(x,y)
   walk+=1
 assert mouth>=14 and minfall>0
 return dict(stage='S531',closed_sloped_aprons=len(obs),unblocked_bedded_runoff_probes=wet,below_original_lip_probes=mouth,underside_seating_probes=mount,clear_earlier_flank_probes=other,unchanged_route_probes=walk,minimum_downhill_step_m=round(minfall,6),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S531 court splash paving']='Two static receiving fans immediately below S507 outfall lips with open ends to original yard. No buried drain, infiltration model, rain capacity estimate or moving water.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
