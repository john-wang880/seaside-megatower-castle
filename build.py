"""S474 planted storm-run margins."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S474 | '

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
from math import pi,sin,cos,sqrt
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-101,-91),(-146,-130),(7,15))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
protect=bvh([o for o in old if o.name.startswith(('S452 |','S135 |','S104 |','S284 |','S272 |','V008 | coastal'))],R)
def ground(x,y):
 q=G((x,y,14),(0,0,-1),7)
 assert q,(x,y)
 return q[0][2]
def plan():
 # Clear skirt zones, split into five separate drifts rather than a planted strip.
 ps=((-98.86,-141.8,1.15,1.52,39),(-97.83,-138.00,.70,1.05,28),(-98.43,-134.80,.95,1.25,36),(-93.91,-140.80,.85,1.82,48),(-93.80,-135.52,1.01,1.47,46))
 r=Random(47497); all=[]
 for k,(x0,y0,a,b,n) in enumerate(ps):
  pts=[];count=0
  while len(pts)<n and count<7000:
   count+=1;ang=r.uniform(0,2*pi);d=sqrt(r.random());x=x0+a*d*cos(ang);y=y0+b*d*sin(ang)
   if abs(sin(1.72*x+2.03*y)+.50*cos(3.13*y))>.98 and r.random()<.79:continue
   if any((x-u)**2+(y-v)**2<.135**2 for u,v,_ in pts):continue
   if -97.70<x<-95.01:continue
   z=ground(x,y);valid=True
   for dx,dy in ((0,0),(.19,0),(-.19,0),(0,.19),(0,-.19)):
    q=protect((x+dx,y+dy,z+.69),(0,0,-1),.83)
    if q:valid=False;break
   if valid:pts.append((x,y,z))
  assert len(pts)==n,(k,len(pts),n)
  all.append(pts)
 return all
def material(n,q):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*q,1);m.use_nodes=True
 s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*q,1);s.inputs['Roughness'].default_value=.86
 return m
def build(groups):
 c=bpy.data.collections.new(P+'South storm run | coastal plantain seed drifts');S.collection.children.link(c)
 colors=(('Silver-green outer leaves',(.293,.408,.212)),('Fresh upright blades',(.350,.482,.257)),('Olive inner leaves',(.214,.336,.144)),('Warm sun edge',(.409,.452,.233)),('Young yellow-green stem',(.455,.476,.262)),('Dry wheat seed crowns',(.479,.367,.167)),('Sealed dark seed ribs',(.321,.263,.132)))
 M=[material(*x) for x in colors];r=Random(4741673)
 for i,pts in enumerate(groups):
  V=[];F=[];J=[]
  def skin(rings,m,n=6,alt=None):
   k=len(V);V.extend(v for ring in rings for v in ring);d=len(rings)
   F.extend([tuple(k+a for a in reversed(range(n))),tuple(k+(d-1)*n+a for a in range(n))]);J.extend([m,m])
   for j in range(d-1):
    for u in range(n):
     p=k+j*n;v=(u+1)%n
     F.append((p+u,p+v,p+v+n,p+u+n));J.append(alt if alt is not None and u in (0,5) else m)
  for x,y,z in pts:
   ph=r.uniform(0,2*pi); size=r.uniform(.68,1.22);n=r.randrange(8,13)
   for j in range(n):
    a=ph+j*2*pi/n+r.uniform(-.18,.18);co=cos(a);si=sin(a)
    L=r.uniform(.11,.24)*size;H=r.uniform(.09,.21)*size;w=r.uniform(.013,.029)*size
    if j%4==0:L*=.54;H*=1.36
    rings=[]
    for t in (0,.16,.42,.69,.89,1):
     X=x+L*t*co+.035*t*t;Y=y+L*t*si-.025*t*t;Z=z-.025+H*(sin(t*1.8)*.72+t*.34)
     inw=w*(.12+.88*sin(pi*t)**.67)*(1-.60*t);th=.0028*(.55+.45*sin(pi*t))
     rings.append([(X-si*inw*cos(v*pi/3),Y+co*inw*cos(v*pi/3),Z+th*sin(v*pi/3)) for v in range(6)])
    skin(rings,(0,1,2,1,3)[j%5],alt=2)
   if r.random()<.69:
    for k in range(2 if r.random()<.38 else 1):
     h=r.uniform(.24,.46)*size;lean=r.uniform(.041,.10);dy=r.uniform(-.077,.013);sx=x+r.uniform(-.018,.018);sy=y+r.uniform(-.016,.018)
     def tube(a,b,radii,mat):
      rings=[]
      for j,rad in enumerate(radii):
       t=a+(b-a)*j/(len(radii)-1);X=sx+lean*t*t;Y=sy+dy*t*t;Z=z-.027+h*t
       rings.append([(X+rad*cos(v*pi/3),Y+rad*sin(v*pi/3),Z) for v in range(6)])
      skin(rings,mat,alt=6 if mat==5 else None)
     tube(0,.91,(.005,.006,.0045,.003),4)
     tube(.81,1.06,(.004,.0125,.0118,.014,.010,.008,.0028),5)
  mesh=bpy.data.meshes.new(P+f'closed leaves and ribbed spikes {i+1}');mesh.from_pydata(V,[],F)
  for m in M:mesh.materials.append(m)
  for f,j in zip(mesh.polygons,J):f.material_index=j
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
  o=bpy.data.objects.new(P+f'Separate colonizing rosette drift {i+1}',mesh);c.objects.link(o)
def qa(groups):
 objs=sorted([o for o in S.objects if o.name.startswith(P)],key=lambda o:o.name);assert len(objs)==5
 t=bvh(objs,R);roots=0;clear=0
 for p,grp in zip(objs,groups):
  bm=bmesh.new();bm.from_mesh(p.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,p.name;bm.free()
  for v in p.data.vertices:
   x,y,z=v.co
   assert -100.4<x<-92.39 and -144.12<y<-132.9 and 9.5<z<11.45,(x,y,z)
   assert not -97.36<x<-95.23,(x,y)
  for x,y,z in grp:
   h=t((x,y,z-.12),(0,0,1),.12);assert h and h[0][2]<z,(x,y,z,h);roots+=1
 for j in range(113):
  y=-143.72+j*.098
  for x in (-97.36,-97.12,-96.84,-96.56,-96.28,-96.,-95.72,-95.47,-95.23):
   assert not t((x,y,12),(0,0,-1),3);clear+=1
 return dict(stage='S474',five_planting_drifts=len(objs),terrain_seated_rosettes=roots,clear_stormrun_probes=clear,old_mesh_digest=digest())
groups=plan();d=digest()
if not verify:build(groups);bpy.context.view_layer.update()
q=qa(groups);assert q['old_mesh_digest']==d
if not verify:
 S['S474 Southern plantain drifts']='Five low coastal plantain seed drifts root in the existing headland on either side of the old storm run. The central silt ribbon, shingle pockets, and open downslope course remain untouched.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
