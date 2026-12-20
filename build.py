"""S504 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S504 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((73,94),(-31,-12),(8,38))
old=[o for o in S.objects if not o.name.startswith(P)]
natural=('V008 | coastal rock','V010 | headland','V002 | western headland')
G=bvh([o for o in old if o.name.startswith(natural)],R)
E=bvh([o for o in old if not o.name.startswith(natural)],R)
def ground(x,y):
 h=G((x,y,37),(0,0,-1),29);assert h,(x,y);return h[0][2]
def surf(t,u):
 a=.7+.20*sin(t*8+.3)
 f=(sin(pi*t)**.76)
 w=(.34+2.12*(sin(pi*t)**.61)*(t**.57))*(.62+.38*min(t/.29,1))
 x=79.78+6.76*t+.41*sin(6.3*t)+u*w*.91
 y=-14.0-9.75*t+.54*sin(3.7*t+.15)+u*w*.39
 g=ground(x,y)
 s=(cos(u*pi/2)**1.07)
 v=f*s*(a+.095*sin(t*18+3*u)+.062*cos(t*36-u*5))-.035
 return x,y,g,v
def build():
 C=bpy.data.collections.new(P+'Southeast shoulder | sorted slate scree');S.collection.children.link(C);M=[]
 for n,c in [('Clay slate fines',(.334,.337,.297)),('Lichen silver slate',(.375,.388,.350)),('Dark fresh slate',(.296,.325,.321)),('Weathered iron mica',(.393,.352,.298)),('Old shoulder transition',(.318,.349,.267)),('Shadow at break',(.234,.241,.236)),('Pale quartz seal',(.548,.533,.472)),('Dry grass rust',(.451,.405,.227))]:
  a=bpy.data.materials.new(P+n);a.diffuse_color=(*c,1);a.use_nodes=True;s=a.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.89;M.append(a)
 def pack(n,V,F,K):
  n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();o=bpy.data.objects.new(n,m);C.objects.link(o)
 N=278;W=80;V=[];F=[];K=[]
 for i in range(N+1):
  for j in range(W+1):
   x,y,g,z=surf(i/N,2*j/W-1);V.append((x,y,g+z))
 L=len(V);V.extend((x,y,ground(x,y)-.69) for x,y,z in V.copy())
 for i in range(N):
  for j in range(W):
   a=i*(W+1)+j;q=(a,a+W+1,a+W+2,a+1);F.extend([q,tuple(L+b for b in q[::-1])])
   p=sin(i*.139+j*.211)+.61*sin(i*.31-j*.41)+.24*sin(i*.59+j*.47)
   edge=min(i/N,1-i/N,j/W,1-j/W)
   K.extend([4 if edge<.067+.03*sin(j*.36+i*1.77) else (2 if p>.65 else 1 if p<-.61 else 3 if p<-.21 else 0),5])
 for i in range(N):
  for j in (0,W):
   a=i*(W+1)+j;F.append((a,a+L,a+L+W+1,a+W+1));K.append(5)
 for i in (0,N):
  for j in range(W):
   a=i*(W+1)+j;F.append((a,a+1,a+L+1,a+L));K.append(5)
 pack('Ground-fitted continuous scree tongue',V,F,K)
 H=bvh([o for o in S.objects if o.name.startswith(P)],R)
 for label,lo,hi,num,seed in [('Angular upper shelf breaks',.15,.62,83,31),('Mingled lower apron chips',.43,.87,160,77)]:
  V,F,K=[],[],[];rng=Random(50400+seed)
  for j in range(num):
   t=rng.uniform(lo,hi);u=max(-.82,min(.82,rng.gauss(.35*sin(t*21),.28)))
   x,y,g,z=surf(t,u);a=-1.04+rng.uniform(-.81,.81)
   ln=(rng.uniform(.10,.36) if j%19 else rng.uniform(.38,.52))*(.64+.62*t)
   wd=ln*rng.uniform(.51,.79);h=ln*rng.uniform(.16,.36);n=rng.choice((5,6,7));v=len(V)
   radii=[rng.uniform(.73,1.13) for s in range(n)]
   mat=rng.choice((1,1,2,2,2,3,3,5,6))
   for level,(r,zoff) in enumerate(((.83,-.034),(1.0,.012),(.57,h))):
    for i in range(n):
     p=2*pi*i/n+.14*sin(i*2)
     a0=r*ln*radii[i]*cos(p);b0=r*wd*radii[i]*sin(p);X=x+a0*cos(a)-b0*sin(a);Y=y+a0*sin(a)+b0*cos(a)
     q=H((X,Y,ground(X,Y)+1.4),(0,0,-1),1.8)
     base=q[0][2] if q else ground(X,Y)
     V.append((X,Y,base+zoff+(0 if level==0 else .055*h*sin(i*2.1))))
   F.append(tuple(v+i for i in range(n)));K.append(5)
   for lev in range(2):
    for i in range(n):
     a1=v+n*lev+i;b1=v+n*lev+(i+1)%n;F.append((a1,b1,b1+n,a1+n));K.append(5 if lev==0 else mat)
   F.append(tuple(v+2*n+i for i in range(n)));K.append(mat)
  pack(label,V,F,K)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==3
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 78.0<x<88.25 and -29.2<y<-13.4 and 8.15<z<31,(o.name,tuple(v.co))
 T=bvh([o for o in obs if 'continuous' in o.name],R);H=bvh(obs,R)
 bearing=crest=clear=separation=0; anomalies=[]; contacts=[]
 for i in range(1,130):
  for u in (-.92,-.67,-.35,0,.35,.67,.92):
   x,y,g,z=surf(i/130,u)
   hi=T((x,y,g+1.25),(0,0,-1),1.66);lo=T((x,y,g-1.32),(0,0,1),1.23)
   if not (hi and lo and abs(hi[0][2]-g-z)<.52 and lo[0][2]<g-.089):anomalies.append((i,u,x,y,g,z,hi,lo))
   bearing+=1;crest+=z>.18
   p=E((x,y,g-.035),(0,0,1),1.2)
   if p:contacts.append((i,u,x,y,p))
   clear+=1
 assert not anomalies and not contacts,(len(anomalies),anomalies[:14],len(contacts),contacts[:14])
 for i in range(19):
  for j in range(58):
   assert not H((89.0+i*.20,-30.1+j*.293,37),(0,0,-1),29),(i,j)
   separation+=1
 return dict(stage='S504',scree_tongues=1,sorted_slate_chips=243,terrain_bearing_probes=bearing,visible_relief_probes=crest,old_feature_clearance_probes=clear,lower_fin_clearance_probes=separation,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S504 Southeast scree tongue']='A diagonal tongue of slate talus connects the high shoulder visually to the lower southeast mineral bluff without touching its existing fins or paths. Angular chips are graded downslope.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
