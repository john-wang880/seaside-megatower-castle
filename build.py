"""S508 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S508 | '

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
R=((-179,-164),(164.70,174.45),(4,25))
terrain='V002 | western headland'
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith(terrain)],R)
E=bvh([o for o in old if not o.name.startswith(terrain)],R)
def ground(x,y):
 h=G((x,y,26),(0,0,-1),23);assert h,(x,y)
 return h[0][2]
def center(t):
 return -173.1+.94*t+.36*sin(pi*t),165.66+6.63*t
def shape(which,t,u):
 x,y=center(t); envelope=sin(pi*t)**.7
 if which==0:
  width=.48+.52*t+.16*sin(pi*t);dx=width*u
  lift=.173*envelope*(1-u*u)**.84
 else:
  side=which;cent=1.36+.72*t+.22*sin(2*pi*t+.3*side)
  width=(.54+.25*t+.13*cos(2*pi*t+side))*envelope+.24
  dx=side*cent+width*u
  corrug=.72+.20*cos(6*pi*t+.55*side)+.08*sin(17*pi*t+u*2.2)
  lift=(1.32 if side<0 else 1.07)*envelope*corrug*max(0,1-u*u)**1.42
  y+=side*.13*sin(pi*t)+.17*u*sin(pi*t)
 x+=dx
 g=ground(x,y)
 return (x,y,g+lift-.035*(1-envelope)-.059*abs(u)**7),g
names=['Wet slate in the natural cleft','Northwest fractured shoulder','Southeast fractured shoulder']
def build():
 cs=bpy.data.collections.new(P+'North bluff rain cleft');S.collection.children.link(cs)
 mats=[]
 for name,rgb in [('wet shadow slate',(.150,.184,.180)),('wet green-black slate',(.158,.190,.183)),('fractured blue slate',(.251,.315,.327)),('grey slate strata',(.322,.362,.351)),('dull ochre lamina',(.411,.353,.252))]:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*rgb,1);mats.append(m)
 for which,name in zip((0,-1,1),names):
  N=96 if not which else 48;M=30 if not which else 16;v=[];f=[];mi=[]
  for bottom in (False,True):
   for i in range(N+1):
    for j in range(M+1):
     p,g=shape(which,i/N,-1+2*j/M);v.append((p[0],p[1],g-.31) if bottom else p)
  k=(N+1)*(M+1)
  def face(a,m):
   f.append(tuple(a));mi.append(m)
  for i in range(N):
   for j in range(M):
    a=i*(M+1)+j;b=a+M+1
    if which==0: m=int((i+j//3)%8 in (2,3))
    else: m=4 if (j+int(2*sin(i*.30))) in (3,12) and i%27<22 else 2+int((j//3+i//6)%4==2)
    face([a,a+1,b+1,b],m);face([a+k,b+k,b+1+k,a+1+k],m)
  perimeter=list(range(M+1))+[i*(M+1)+M for i in range(1,N+1)]+[N*(M+1)+j for j in range(M-1,-1,-1)]+[i*(M+1) for i in range(N-1,0,-1)]
  for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):face([a+k,b+k,b,a],0 if not which else 2)
  me=bpy.data.meshes.new(P+name);me.from_pydata(v,[],f);me.update()
  assert not me.validate()
  for m in mats:me.materials.append(m)
  for poly,m in zip(me.polygons,mi):poly.material_index=m
  ob=bpy.data.objects.new(P+name,me);cs.objects.link(ob)
def qa():
 objs=[o for o in S.objects if o.name.startswith(P)]
 assert len(objs)==3
 contact=buried=oldclear=0
 for which,name in zip((0,-1,1),names):
  o=bpy.data.objects[P+name];bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>.1,name
  bm.free()
  for i in range(1,40):
   for j in range(13):
    u=-1+2*j/12;p,g=shape(which,i/40,u)
    assert p[2]>=g-.10
    if j in (0,12):
     assert p[2]<g;buried+=1
    else:contact+=1
    h=E((p[0],p[1],25.5),(0,0,-1),22)
    assert not h or h[0][2]<g-.023,(name,p,g,h)
    oldclear+=1
 H=bvh([o for o in objs if 'shoulder' in o.name],R)
 C=bvh([o for o in objs if 'natural cleft' in o.name],R)
 floor=[];wet_heights=[];open_count=wet_count=0
 for i in range(1,33):
  t=i/33;x,y=center(t);z=ground(x,y);floor.append(z)
  for j in range(11):
   xx=x-.24+.048*j
   assert not H((xx,y,25),(0,0,-1),21),(i,j)
   open_count+=1
   h=C((xx,y,25),(0,0,-1),21)
   if h and h[0][2]>=ground(xx,y):wet_count+=1
   if j==5: assert h; wet_heights.append(h[0][2])
 assert wet_count>250
 assert floor[0]-floor[-1]>5 and all(b<a for a,b in zip(wet_heights,wet_heights[1:])) and all(b<a for a,b in zip(floor,floor[1:])),floor
 return dict(stage='S508',closed_grounded_batches=3,cleft_plan_length_m=6.7,underlying_descent_m=round(floor[0]-floor[-1],3),terrain_surface_samples=contact,buried_margin_samples=buried,old_feature_separation_probes=oldclear,unblocked_channel_probes=open_count,visible_wet_floor_probes=wet_count,old_mesh_digest=digest())
d=digest()
if not verify: build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S508 North bluff runoff cleft']='Below the preserved north slump blocks: two grounded fractured slate shoulders and a descending exposed wet slate channel. Static geology, not a fluid simulation.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
