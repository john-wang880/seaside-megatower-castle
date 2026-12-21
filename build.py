"""S532 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S532 | '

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
from random import Random
from math import sin,cos,pi,hypot
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);verify='verify' in args
R=((-151.4,-125.5),(-33.5,-20.5),(20.2,39.4))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
E=bvh([o for o in old if not o.name.startswith(('V002 | western headland','Open sea |','Broken coastal surf'))],R)
def ground(x,y):
 a=G((x,y,34.9),(0,0,-1),14.6)
 assert a,(x,y)
 return a[0][2]
def obstruction(x,y):
 z=ground(x,y);a=E((x,y,z+1.40),(0,0,-1),1.38)
 return a
centers=[(-146.6,-27.45,2.13,1.26,9),(-139.6,-25.98,2.37,1.60,10),(-131.8,-28.13,2.08,1.16,8)]
colors=[('root and old rachis',(.195,.169,.096)),('yellow green stipe',(.384,.435,.163)),('underside moss green',(.175,.287,.103)),('shadow leaflet',(.233,.370,.119)),('fern green',(.317,.475,.147)),('fanned brass-green',(.429,.526,.214)),('lime tip',(.464,.571,.215)),('late amber tips',(.558,.466,.159))]
def build():
 c=bpy.data.collections.new(P+'Three fern drifts between west woodland and aspen glade');S.collection.children.link(c);mats=[]
 for n,col in colors:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.87
  mats.append(m)
 def mesh(label,q):
  V,F,K=q;n=P+label;d=bpy.data.meshes.new(n);d.from_pydata(V,[],F);d.update()
  for m in mats:d.materials.append(m)
  for f,k in zip(d.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  o=bpy.data.objects.new(n,d);c.objects.link(o);return o
 def tube(q,points,rs):
  V,F,K=q;n=len(V);N=6
  for i,(p,r) in enumerate(zip(points,rs)):
   t=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
   L=t.cross(Vector((.1,1,.02))).normalized();B=t.cross(L)
   for j in range(N):
    a=pi*j/3;V.append(tuple(p+r*(cos(a)*L+sin(a)*B)))
  F.append(tuple(n+j for j in range(N)));K.append(0)
  for i in range(len(points)-1):
   for j in range(N):
    a=n+i*N+j;b=n+i*N+(j+1)%N;F.append((a,b,b+N,a+N));K.append(0 if i<2 else 1)
  k=n+(len(points)-1)*N;F.append(tuple(k+j for j in range(N)));K.append(1)
 def pinna(q,p,dx,w,l,k):
  V,F,K=q;n=len(V)
  D=dx.normalized();L=D.cross(Vector((0,0,1))).normalized()
  V.extend(tuple(a) for a in (p,p+D*l*.43-L*w,p+D*l*.72-L*w*.58,p+D*l+Vector((0,0,-.025)),p+D*l*.70+L*w*.64,p+D*l*.41+L*w,p+D*l*.47+Vector((0,0,w*.44)),p+D*l*.47-Vector((0,0,w*.11))))
  for j in range(6):
   r=(j+1)%6;F.extend(((n+6,n+j,n+r),(n+7,n+r,n+j)));K.extend((k if j<3 else max(3,k-1),2))
 rng=Random(53217);accepted=[]
 for ci,(X,Y,rx,ry,N) in enumerate(centers):
  pts=[]
  for j in range(1600):
   if len(pts)==N:break
   u=rng.uniform(-1,1);v=rng.uniform(-1,1)
   if u*u+v*v>1:continue
   x=X+rx*u;y=Y+ry*v;h=rng.uniform(.56,.99)*(.96-.09*u+.1*(1-abs(v)));span=h*.92
   if any(hypot(x-a,y-b)<.62+.17*h for a,b,_ in accepted):continue
   if any(obstruction(x+f*span*cos(i*pi/6),y+f*span*sin(i*pi/6)) for i in range(12) for f in (.31,.69,1.0)):continue
   pts.append((x,y,h));accepted.append((x,y,h))
  assert len(pts)==N,(ci,len(pts),N)
  for ind,(x,y,H) in enumerate(pts):
   z=ground(x,y);q=[[],[],[]];p0=Vector((x,y,z-.073));az0=rng.uniform(0,2*pi);nf=7+(ind%3==0)
   for j in range(nf):
    az=az0+2*pi*j/nf+rng.uniform(-.22,.22)
    U=Vector((cos(az),sin(az),0));V=Vector((-sin(az),cos(az),0));W=Vector((0,0,1))
    f=H*rng.uniform(.72,1.11);run=H*rng.uniform(.73,1.02)
    if j==0:run*=.57;f*=1.18
    ch=rng.uniform(-.15,.13)
    def axis(t):
     return p0+U*(run*t**1.28)+V*(ch*t*t)+W*(.071*t+f*sin(1.90*t)**.81)
    tube(q,[axis(k/15) for k in range(16)],[.022*(1-k/15)**1.16+.003 for k in range(16)])
    pairs=8+j%3
    for k in range(pairs):
     t=.255+.68*k/(pairs-1)
     l=(.135+.093*sin(pi*(k+.78)/(pairs+.4)))*(1-.63*t)*H*1.5
     for s in (-1,1):
      T=t+s*.011
      p=axis(T);d=V*s*(.81-.18*t)+U*(.30+.36*t)-W*(.19+.22*t)
      k0=7 if j==nf-1 and rng.random()<.21 else (6 if t>.71 else rng.choice((4,4,4,5,5)))
      pinna(q,p,d,l*(.255+rng.random()*.065),l,k0)
    pinna(q,axis(.935),U+W*.045,.025*H,.112*H,6)
   o=mesh(f'Drift {ci+1} fern {ind+1:02d} | rooted arching fronds and pinnae',q)
   o['root_xy']=(x,y);o['fronds']=nf
def qa():
 obs=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name);assert len(obs)==27
 N=bvh(obs,R);roots=near=fronds=large=protected=0
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1e-4 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
  x,y=o['root_xy'];z=ground(x,y);fronds+=o['fronds'];a=N((x,y,z-.22),(0,0,1),.35)
  assert a and a[0][2]<z-.039,(o.name,a,z)
  roots+=1
  for j in range(18):
   u=j*pi/9
   for d in (.18,.37,.59):
    a=x+d*cos(u);b=y+d*sin(u)
    assert not obstruction(a,b),(o.name,a,b,obstruction(a,b))
    near+=1
  zs=[v.co.z-z for v in o.data.vertices];assert max(zs)<1.5 and max(zs)>.54
  if max(zs)>.85:large+=1
 for y in (-31.4,-31.05,-30.70,-30.39,-22.70,-22.33):
  for k in range(71):
   x=-149.6+k*.32
   assert not N((x,y,33),(0,0,-1),12),(x,y)
   protected+=1
 return dict(stage='S532',fern_drift_groups=3,closed_rooted_plants=len(obs),checked_buried_stipes=roots,modeled_arching_fronds=fronds,canopies_over_85cm=large,older_feature_clearance_probes=near,protected_open_ground_probes=protected,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S532 West lee fern succession']='Three discrete drifts north of the aspen glade, preserving the open strip and established trees. Static modeled foliage.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
