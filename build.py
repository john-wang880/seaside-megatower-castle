"""S530 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S530 | '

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
from math import pi,sin,cos,hypot
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]); verify='verify' in sys.argv[sys.argv.index('--')+2:]
R=((85.6,95.1),(58.8,64.6),(8,30.9))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V010 | headland')],R)
E=bvh([o for o in old if not o.name.startswith(('V010 | headland','Open sea |','Broken coastal surf'))],R)
def g(x,y):
 p=G((x,y,30.8),(0,0,-1),22.7)
 assert p,(x,y)
 return p[0][2]
def occupied(x,y,h=1.6):
 z=g(x,y);a=E((x,y,z+h),(0,0,-1),h+.05)
 return bool(a and a[0][2]>z+.020)
def middle(t):return 87.53+5.37*t,62.6+.59*sin(pi*t)-1.06*t
def half(t):return .49+1.18*sin(pi*t)**.73+.16*sin(8*t)+.14*sin(17*t)*sin(pi*t)
colors=((.25,.255,.249),(.327,.313,.286),(.397,.355,.305),(.344,.360,.339),(.203,.215,.216),(.435,.414,.365),(.333,.369,.277))
names=('dark ash-grey fines','weathered ochre grit','buff fractured facets','oxidized grey cleavage','interior dip shadow','pale limestone bedding','mossy crust')
def build():
 c=bpy.data.collections.new(P+'Bedded talus under east saltwind pines');S.collection.children.link(c);mats=[]
 for n,col in zip(names,colors):
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.94
  mats.append(m)
 def mesh(label,V,F,M):
  name=P+label; d=bpy.data.meshes.new(name);d.from_pydata(V,[],F);d.update()
  for m in mats:d.materials.append(m)
  for p,j in zip(d.polygons,M):p.material_index=j
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  o=bpy.data.objects.new(name,d);c.objects.link(o)
 def sweep(label,r,paint):
  w=len(r[0]);n=len(r);F=[tuple(reversed(range(w)))];M=[0]
  for i in range(n-1):
   for j in range(w):
    a=i*w+j;b=i*w+(j+1)%w
    F.extend(((a,b,b+w),(a,b+w,a+w)));M.extend(paint(i,j))
  F.append(tuple(range((n-1)*w,n*w)));M.append(0)
  mesh(label,sum(r,[]),F,M)
 rings=[]
 section=((-1.0,-.18),(-.91,.01),(-.76,.066),(-.53,.145),(-.30,.102),(0,.087),(.30,.129),(.54,.155),(.77,.094),(.91,.021),(1.,-.15),(.6,-.23),(-.63,-.25))
 for i in range(57):
  t=i/56;x,y=middle(t);r=[]
  for j,(u,z) in enumerate(section):
   Y=y+u*half(t)+.05*sin(i*.54+j*.21)*sin(pi*t);X=x+.04*sin(j*.57+i*.18)*sin(pi*t)
   z1=z*(.32+.68*sin(pi*t)**.7)+.011*sin(i*.7+j) if z>0 else z
   if z>0:z1-=.13*(1-sin(pi*t)**.43)+.048*(.5+.5*sin(i*.69+j*.93))*(abs(u)**1.5)
   if z1>.028 and occupied(X,Y):z1=-.045
   r.append((X,Y,g(X,Y)+z1))
  rings.append(r)
 def paint(i,j):
  u=sin(i*.28+j*.73)+.45*cos(i*.5-j*.59)+.23*sin(i*1.1+j*1.22)
  if j in (0,9,10,11,12):return (6 if j in (0,9) and u>.28 else 4,)*2
  a=0 if u<-.85 else 1 if u<-.17 else 3 if u<.82 else 2
  p=(i*73+j*47)%23
  return a,(5 if p<2 and j in (2,3,4,5,6,7) else 2 if p==7 and j in (2,4,6) else a)
 sweep('Fitted ash to buff talus fan with buried margins',rings,paint)
 rng=Random(53023);accepted=[]
 for k in range(1800):
  if len(accepted)>=23:break
  t=rng.uniform(.09,.90);x,y=middle(t);y+=rng.uniform(-.70,.70)*half(t)
  r=(rng.uniform(.16,.34) if len(accepted)<6 else rng.uniform(.07,.18));b=r*rng.uniform(.60,.94)
  strength=(1.04-.31*t)*rng.uniform(.43,.97);h=r*strength+.085
  a=rng.uniform(-.47,.61)
  if any(hypot(x-X,y-Y)<r+R0+.034 for X,Y,R0 in accepted):continue
  checks=[(x,y)]+[(x+r*1.13*cos(j*pi/6),y+r*1.13*sin(j*pi/6)) for j in range(12)]
  if any(occupied(X,Y,max(1.2,h+.20)) for X,Y in checks):continue
  V=[];N=9;rad=[rng.uniform(.84,1.13) for j in range(N)]
  for m,(scale,z) in enumerate(((.82,-.24),(1.,.15*h),(.69,.82*h),(.42,h))):
   for j in range(N):
    A=2*pi*j/N+.17*m;u=r*scale*rad[j]*cos(A);w=b*scale*rad[j]*sin(A)
    X=x+u*cos(a)-w*sin(a)+(.11*m*r);Y=y+u*sin(a)+w*cos(a)
    V.append((X,Y,g(X,Y)+z+.028*sin(j*.88+m)))
  if any(z-g(X,Y)>.07 and occupied(X,Y,max(1.25,h+.20)) for X,Y,z in V):continue
  F=[tuple(reversed(range(N)))];M=[4]
  for m in range(3):
   for j in range(N):
    i=m*N+j;l=m*N+(j+1)%N
    F.extend(((i,l,l+N),(i,l+N,i+N)))
    M.extend((1,3) if m==1 and j%3!=0 else (3,5) if m==2 and j%3==1 else (4,0) if m==0 else (2,3))
  F.append(tuple(range(3*N,4*N)));M.append((3,2,5,6)[len(accepted)%4])
  accepted.append((x,y,r));mesh(f'Graded embedded angular fragment {len(accepted):02d}',V,F,M)
 assert len(accepted)==23,len(accepted)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==24
 buried=0;face=0;clashes=[]
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>0 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co;h=z-g(x,y)
   if h<-.08:buried+=1
   if h>.055:
    if occupied(x,y,max(1.25,h+.20)):clashes.append((o.name,tuple(v.co)))
    face+=1
 assert not clashes,clashes[:12]
 H=bvh(obs,R);present=0;free=0;zs=[]
 for i in range(69):
  t=(i+.5)/69;x,y=middle(t);zs.append(g(x,y))
  for j in (-.52,0,.52):
   Y=y+j*half(t);v=H((x,Y,30.8),(0,0,-1),22.7)
   if v and v[0][2]>g(x,Y)+.020:present+=1
  for j in (-1.17,1.17):
   Y=y+j*half(t);assert not H((x,Y,30.8),(0,0,-1),22.7),(x,Y)
   free+=1
 assert present>=128 and zs[0]-zs[-1]>6.5,(present,zs[0]-zs[-1])
 return dict(stage='S530',closed_embedded_meshes=len(obs),retained_old_feature_probes=face,buried_vertices=buried,visible_fan_surface_probes=present,clear_existing_flank_probes=free,ground_center_net_drop_m=round(zs[0]-zs[-1],4),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S530 Northeast talus']='Static tapered talus below S123 saltwind pines; older heath and bluff ribs untouched. No falling-rock simulation.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
