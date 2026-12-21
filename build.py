"""S537 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S537 | '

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
from random import Random
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
R=((-58.4,-56.60),(-64.40,-61.99),(14.33,17.1))
old=[o for o in S.objects if not o.name.startswith(P)]
E=bvh(old,R)
Y=(-64.178,-62.174); X=-56.975; Z=16.483
clumps=[(-63.708,.47,0),(-63.48,.43,1),(-63.22,.52,0),(-62.98,.40,2),(-62.75,.49,1),(-62.51,.44,0)]
def build():
 C=bpy.data.collections.new(P+'Suspended herb-drying rail above the harvest sorting bench');S.collection.children.link(C)
 M=[]
 for name,c in [('smoke cured chestnut',(.284,.170,.102)),('worn grain',(.403,.268,.148)),('aged bronze',(.290,.315,.244)),('pale braided flax',(.594,.465,.285)),('dried stems',(.374,.345,.170)),('grey sage underside',(.311,.382,.295)),('dark dry herb',(.240,.340,.190)),('warm green tips',(.424,.491,.274)),('ochre seed heads',(.645,.501,.249)),('rust-orange petals',(.607,.347,.174)),('lavender dry bracts',(.415,.351,.470))]:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*c,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.81
  if name=='aged bronze':bs.inputs['Metallic'].default_value=.48
  M.append(m)
 def mesh(label,q):
  V,F,K=q;name=P+label;d=bpy.data.meshes.new(name);d.from_pydata(V,[],F);d.update()
  for m in M:d.materials.append(m)
  for f,k in zip(d.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  o=bpy.data.objects.new(name,d);C.objects.link(o)
 def tube(q,points,radii,k,N=8,loop=False):
  V,F,K=q;n=len(V)
  dirs=[((points[(i+1)%len(points)]-points[i-1]) if loop else (points[min(i+1,len(points)-1)]-points[max(i-1,0)])).normalized() for i in range(len(points))]
  idx=min(range(3),key=lambda i:max(abs(d[i]) for d in dirs));ref=Vector(tuple(1 if i==idx else 0 for i in range(3)))
  for i,(p,r,D) in enumerate(zip(points,radii,dirs)):
   T=D.cross(ref).normalized();B=D.cross(T)
   for j in range(N):a=2*pi*j/N;V.append(tuple(p+r*(T*cos(a)+B*sin(a))))
  for i in range(len(points) if loop else len(points)-1):
   p=(i+1)%len(points)
   for j in range(N):
    u=(j+1)%N;F.append((n+i*N+j,n+i*N+u,n+p*N+u,n+p*N+j));K.append(k if k!=0 or (i+j)%4 else 1)
  if not loop:
   F.extend((tuple(reversed(range(n,n+N))),tuple(range(len(V)-N,len(V)))));K.extend((k,k))
 def leaf(q,p,a,w,l,k):
  V,F,K=q;n=len(V);D=a.normalized();L=D.cross(Vector((0,0,1))).normalized()
  if L.length<.01:L=Vector((1,0,0))
  W=L.cross(D)
  V.extend(tuple(v) for v in (p,p+l*.37*D+w*L,p+l*D,p+l*.44*D-w*L,p+l*.45*D+w*.29*W,p+l*.44*D-w*.23*W))
  for j in range(4):
   r=(j+1)%4;F.extend(((n+4,n+j,n+r),(n+5,n+r,n+j)));K.extend((k,5))
 q=[[],[],[]]
 tube(q,[Vector((X,y,Z)) for y in (-64.295,-64.245,-64.198,-63.69,-63.08,-62.63,-62.15,-62.092,-62.036)],
      (.023,.038,.041,.042,.041,.039,.040,.038,.022),0,10)
 mesh('Eased continuous chestnut drying rail',q)
 for i,y in enumerate(Y):
  q=[[],[],[]]
  for z in (16.417,16.574):
   tube(q,[Vector((-56.810,y,z)),Vector((-56.857,y,z)),Vector((-56.902,y,z-.001)),Vector((-56.942,y,z-.027)),Vector((X,y,z-.045))],[.017,.022,.022,.019,.012],2,8)
  tube(q,[Vector((X+.049*cos(a*pi/12),y,Z+.049*sin(a*pi/12))) for a in range(24)],[.011]*24,2,8,True)
  mesh('Offset bronze collar and captured post bolts '+str(i+1),q)
 for i,(y,l,ty) in enumerate(clumps):
  r=Random(55100+i);x=X+r.uniform(-.027,.008)
  q=[[],[],[]]
  tube(q,[Vector((X+.045*cos(a*pi/12),y+.003*cos(a*pi/6),Z+.045*sin(a*pi/12))) for a in range(24)],[.0058]*24,3,7,True)
  tube(q,[Vector((X-.017,y,Z-.039)),Vector((x-.006,y-.007,Z-.108)),Vector((x,y,Z-.147)),Vector((x+.007,y+.011,Z-.18))],[.006,.0055,.006,.0048],3,7)
  for j in range(3):
   rr=.021+j*.001
   tube(q,[Vector((x+rr*cos(a*pi/9),y+rr*sin(a*pi/9),Z-.165-j*.009+.002*sin(a*pi/3))) for a in range(18)],[.0047]*18,3,6,True)
  mesh('Flax tie and binding '+str(i+1),q)
  q=[[],[],[]]
  for s in range(8+2*(ty==0)):
   t=s*pi*.763+r.uniform(-.22,.22);u=Vector((cos(t),sin(t),0));v=Vector((-sin(t),cos(t),0))
   p=Vector((x,y,Z-.159))+u*r.uniform(.003,.015)
   h=l*r.uniform(.62,.98);dr=r.uniform(.030,.082)*(1 if ty!=2 else .78)
   def axis(g):return p+u*(g**1.23*dr)+Vector((0,0,-g*h))
   tube(q,[axis(j/10) for j in range(11)],[.0047-.0028*j/10 for j in range(11)],4,6)
   for j in range(5 if ty!=1 else 7):
    g=.28+.64*j/(4 if ty!=1 else 6)
    for sign in (-1,1):
     D=sign*v*.75+u*.49+Vector((0,0,-.45))
     width=r.uniform(.009,.018) if ty==0 else r.uniform(.004,.009)
     leaf(q,axis(g+sign*.012),D,width,r.uniform(.034,.083)*(1 if ty==0 else .8),(6 if (i+j)%3 else 7) if ty!=1 or j<3 else 10)
   if ty!=0:
    for q1 in range(5):
     D=u*cos(q1*1.256)+v*sin(q1*1.256)+Vector((0,0,-.52))
     leaf(q,axis(1),D,.009,.024+r.uniform(0,.008),8 if ty==1 else 9)
  mesh('Bunched '+('silver sage','dry lavender','seed and calendula')[ty]+' '+str(i+1),q)
def qa():
 obs=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name);assert len(obs)==15,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1e-7 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
 N=bvh(obs,R);attach=rail=ties=space=route=0
 for y in Y:
  for z in (16.417,16.574):
   a=E((-57.105,y,z),(1,0,0),.37);b=N((-57.105,y,z),(1,0,0),.37)
   assert a and 'roof frame column' in a[1] and b and 'bronze collar' in b[1],(y,z,a,b)
   for x in (-56.854,-56.838,-56.824):
    q=N((x,y,z+.057),(0,0,-1),.119);assert q and 'bronze collar' in q[1],(x,y,z,q);attach+=1
 for i in range(91):
  y=-64.21+i*.022
  q=N((X,y,16.58),(0,0,-1),.137);assert q,(y,q);rail+=1
 for y,l,ty in clumps:
  q=N((X,y,Z+.069),(0,0,-1),.057)
  assert q and 'binding' in q[1],(y,q);ties+=1
  for x in (-57.07,-57.03,-56.99,-56.95,-56.91,-56.87):
   for d in (-.079,0,.079):
    q=E((x,y+d,15.66),(0,0,-1),.35)
    assert q and 'sorting surface' in q[1] and abs(q[0][2]-15.36)<.01,(x,y,d,q);space+=1
 for x in (-58.31,-58.1,-57.90,-57.69,-57.48,-57.25,-57.17):
  for i in range(44):
   y=-64.28+i*.045
   assert not N((x,y,16.81),(0,0,-1),2.36),(x,y);route+=1
 floor=min(v.co.z for o in obs if 'Bunched' in o.name for v in o.data.vertices)
 assert floor-15.36>.39,floor
 return dict(stage='S537',closed_mesh_batches=len(obs),hung_herb_bunches=len(clumps),post_junctions=attach,rail_continuity=rail,hung_flax_ties=ties,sorting_surface_checks=space,clear_walkway=route,minimum_herb_to_table_clearance_m=round(floor-15.36,4),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S537 Harvest shelter drying rail']='Open aired six herb bundles over the back of the original sorting table, captured by an oak rail and bronze collars on the east timbers. Main work route and table remain clear.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
