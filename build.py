"""S536 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S536 | '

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
from math import sin,cos,pi,hypot
from random import Random
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
R=((-278,-264),(-44,-18),(-2,16.9))
old=[o for o in S.objects if not o.name.startswith(P)]
terrain=('V002 | western headland',);sea=('Open sea |','Broken coastal surf','Distant ocean','V010 | headland')
G=bvh([o for o in old if o.name.startswith(terrain)],R)
E=bvh([o for o in old if not o.name.startswith(terrain+sea)],R)
def g(x,y):
 a=G((x,y,16.82),(0,0,-1),18.4);assert a,(x,y);return a[0][2]
def pset():
 for i,(x,y,rx,ry,az) in enumerate(((-273.08,-39.09,1.32,2.10,-.098),(-272.9,-31.24,1.26,2.10,.13),(-271.59,-23.03,1.20,1.94,-.15))):
  r=Random(9187+17*i);N=28
  d=[]
  for j in range(N):
   a=2*pi*j/N; a+=.025*sin(3*a+i);f=1+.133*sin(3*a+i)+.056*sin(6*a+.8*i)+r.uniform(-.045,.045)
   u,v=rx*f*cos(a),ry*f*sin(a)
   d.append((u*cos(az)-v*sin(az),u*sin(az)+v*cos(az),r.uniform(-1,1)))
  def xy(f,j):
   u,v,_=d[j];return x+f*u,y+f*v
  tests=[g(*xy(f,j)) for f in (.0,.16,.33,.49,.63,.72) for j in range(N)]
  W=max(tests)+.123+(.016*i)
  yield i,d,xy,W
def build():
 C=bpy.data.collections.new(P+'Three wave-filled catch cups below the western rock gate');S.collection.children.link(C)
 M=[]
 for n,c,r in [('deep washed schist',(.129,.180,.205),.92),('slate blue cleavage',(.237,.300,.325),.86),('faint auburn oxide',(.356,.304,.247),.84),('pale broken quartz thread',(.550,.535,.451),.9),('organically darkened wet line',(.109,.225,.204),.73),('damp slate fines',(.164,.238,.230),.84),('sheltered shallow water',(.096,.395,.409),.27),('calmer deeper center',(.060,.303,.344),.23)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
  if 'water' in n or 'deeper' in n:bs.inputs['IOR'].default_value=1.333
  M.append(m)
 for i,d,xy,W in pset():
  N=len(d)
  def part(name,vertices,rings,rule,cap):
   v=vertices;f=[];k=[]
   for z in range(1,rings):
    for j in range(N):
     a=(z-1)*N+j;b=(z-1)*N+(j+1)%N;f.append((a,b,b+N,a+N));k.append(rule(z,j))
   if cap==0:
    f.append(tuple(reversed(range(N))));k.append(0)
    Z=len(v);v.append((*xy(0,0),W-.135))
    for j in range(N):f.append(((rings-1)*N+j,(rings-1)*N+(j+1)%N,Z));k.append(5)
   else:
    f.append(tuple(reversed(range(N))));k.append(7)
    Z=len(v);v.append((*xy(0,0),W))
    for j in range(N):f.append(((rings-1)*N+j,(rings-1)*N+(j+1)%N,Z));k.append(7)
   mesh=bpy.data.meshes.new(P+name);mesh.from_pydata(v,[],f);mesh.update()
   for m in M:mesh.materials.append(m)
   for f,m in zip(mesh.polygons,k):f.material_index=m
   bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
   o=bpy.data.objects.new(P+name,mesh);C.objects.link(o)
  V=[]
  # Walk from the buried skirt up the outer fracture, then descend into the eroded cup.
  for f in (1.015,1.082,1.032,.980,.918,.820,.754,.714,.675,.515,.285,.120):
   for j in range(N):
    x,y=xy(f,j);u,v,h=d[j];Z=g(*xy(1.015,j));a=2*pi*j/N
    crest=max(W+.245+.053*h+.038*sin(3*a),Z+.35+.072*h)
    if f==1.015:z=Z-.23
    elif f==1.082:z=Z+.045+.041*h
    elif f==1.032:z=Z+.135+.062*h
    elif f==.980:z=Z+.198+.079*h
    elif f==.918:z=.43*(Z+.23)+.57*crest
    elif f==.820:z=crest
    elif f==.754:z=W+.091+.017*h
    elif f==.714:z=W
    elif f==.675:z=W-.084-.017*h
    else:z=W-.161-.028*h
    V.append((x,y,z))
  def shale(z,j):
   if z>=8:return 4 if z<10 else 5
   if z==7:return 1 if j%4 else 4
   if z in (3,4) and ((j+2*i)%13 in (2,3,4,5)):return 3
   if z==3 and j%7<2:return 2
   return 0 if (z+j)%5<2 else 1
  part(f'Perched cup {i+1} | closed split shale bowl',V,12,shale,0)
  VV=[]
  for f,z in ((.672,W-.111),(.714,W),(.551,W),(.384,W)):
   for j in range(N):VV.append((*xy(f,j),z))
  part(f'Perched cup {i+1} | static water lens',VV,4,lambda z,j:7 if z==3 and (j+2*i)%9>4 or z>=4 else 6,1)
def qa():
 obs=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name);assert len(obs)==6,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1e-5 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
 N=bvh(obs,R);water=rim=old_ok=gaps=bearing=0;levels=[]
 for i,d,xy,W in pset():
  levels.append(round(W,4))
  for j in range(len(d)):
   for f in (0,.25,.45,.61,.69):
    x,y=xy(f,j); gz=g(x,y)
    a=N((x,y,15.9),(0,0,-1),16.8);assert a and 'water lens' in a[1] and abs(a[0][2]-W)<.0001 and W-gz>.066,(i,j,f,a,gz,W)
    water+=1
   for f in (.74,.78,.82,.90,1.0,1.07):
    x,y=xy(f,j);gz=g(x,y);q=E((x,y,max(gz+1.6,W+1.6)),(0,0,-1),max(gz+1.6,W+1.6)-gz+.06)
    assert not q,(i,j,f,q)
    old_ok+=1
   x,y=xy(.819,j);a=N((x,y,15.9),(0,0,-1),16.8);assert a and 'shale bowl' in a[1] and a[0][2]>W+.13,(i,j,a,W)
   rim+=1
   x,y=xy(1.021,j);gz=g(x,y);a=N((x,y,gz-.65),(0,0,1),.65);assert a and a[0][2]<gz-.045,(i,j,a,gz)
   bearing+=1
 for y in (-35.73,-35.47,-35.21,-27.80,-27.52,-27.25,-20.26):
  for j in range(32):
   x=-275.2+.173*j;assert not N((x,y,15.9),(0,0,-1),16.8),(x,y)
   gaps+=1
 return dict(stage='S536',closed_parts=len(obs),perched_pools=3,sampled_water_heights_m=levels,level_water_checks=water,freeboard_checks=rim,seating_checks=bearing,old_feature_clearance=old_ok,washway_clearance=gaps,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S536 Western washway pools']='Three bedded schist bowls with distinct water levels and shallow eroded rims. Gaps, existing rock gate, storm bench and the main sea remain. Static geometry, not tide or overtopping simulation.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
