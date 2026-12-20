"""S516 west lee aspen succession."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S516 | '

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
R=((-150,-124),(-47.4,-30.1),(16,35))
base='V002 | western headland';old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith(base)],R)
E=bvh([o for o in old if not o.name.startswith((base,'Open sea |'))],R)
D=[(-144.28,-41.32,6.30,.228,.7),(-139.66,-39.24,7.06,.247,2.1),(-133.97,-42.60,5.89,.212,3.72),(-136.50,-34.63,5.10,.180,4.51),(-130.05,-36.54,6.12,.221,5.31)]
def ground(x,y):
 r=G((x,y,34),(0,0,-1),18);assert r,(x,y);return r[0][2]
def rootpath(i,j):
 x,y,h,r,p=D[i];theta=p+j*pi*2/5;L=.67+.13*cos(j*6+p)+.19*h/7
 path=[]
 for k in range(12):
  t=k/11;a=x+L*t*cos(theta+.20*t);b=y+L*t*sin(theta+.20*t)
  path.append((a,b,ground(a,b)+r*.29*(1-t)-.045))
 return path
def build():
 C=bpy.data.collections.new(P+'West lee | small aspen succession glade');S.collection.children.link(C)
 M=[]
 for n,c in [('Shadow bark fissure',(.207,.238,.177)),('Silver ash-green bark',(.473,.514,.400)),('Pale aspen bark',(.605,.637,.514)),('Root moss',(.346,.395,.223)),('Olive shaded leaves',(.237,.338,.129)),('Aspen mid green',(.374,.482,.181)),('Lime canopy tips',(.515,.595,.238)),('Amber canopy edges',(.608,.502,.211))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.83
  M.append(m)
 def mesh(n,Q):
  V,F,K=Q;name=P+n;m=bpy.data.meshes.new(name);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();C.objects.link(bpy.data.objects.new(name,m))
 def tube(Q,points,radii,N,phase,role):
  V,F,K=Q;n=len(V);L=len(points)
  for i,(q,r) in enumerate(zip(points,radii)):
   q=Vector(q);direction=(Vector(points[min(i+1,L-1)])-Vector(points[max(i-1,0)])).normalized()
   v=direction.cross(Vector((0,1,0)))
   if v.length<.15:v=direction.cross(Vector((1,0,0)))
   u=v.normalized();v=direction.cross(u)
   for j in range(N):
    a=2*pi*j/N;rr=r*(1+.09*sin(5*a+phase+.1*i)+.044*sin(3*a+i*.31))
    V.append(tuple(q+rr*(u*cos(a)+v*sin(a))))
  F.append(tuple(n+i for i in range(N)));K.append(1)
  for i in range(L-1):
   for j in range(N):
    a=n+i*N+j;b=n+i*N+(j+1)%N;F.append((a,b,b+N,a+N))
    if role=='root':k=3 if cos(j+phase)>.1 else 0
    elif i<2 and role=='leader':k=(0,1,3)[(j+i)%3]
    elif (i*17+j*11+int(1.5*phase))%37 in (0,1,2) or (i%9==4 and j%8 in (2,3)):k=0
    else:k=1 if sin(j*.43+phase)<-.2 else 2
    K.append(k)
  F.append(tuple(n+(L-1)*N+i for i in range(N)));K.append(1)
 def clump(Q,c,sx,sy,sz,az,p,col):
  V,F,K=Q;n=len(V);N=12;L=6
  X,Y,Z=c;ux,uy=cos(az),sin(az);vx,vy=-uy,ux
  V.append((X-.04*ux,Y-.04*uy,Z-.94*sz))
  for row in range(1,L):
   h=-cos(pi*row/L);w=sin(pi*row/L)
   for j in range(N):
    a=j*2*pi/N+.108*sin(j*1.24+row*.7+p)
    w1=w*(1+.13*cos(3*a+p)+.073*sin(7*a+1.6*row)+.042*sin(5*a+p))
    dx=w1*sx*cos(a);dy=w1*sy*sin(a)
    V.append((X+dx*ux+dy*vx,Y+dx*uy+dy*vy,Z+sz*(h+.085*w*cos(a*3+p))))
  T=len(V);V.append((X+.045*ux,Y+.045*uy,Z+sz))
  for j in range(N):
   q=(j+1)%N;F.append((n,n+1+j,n+1+q));K.append(4)
   for k in range(L-2):
    a=n+1+k*N+j;b=n+1+k*N+q
    F.append((a,b,b+N,a+N));v=sin(.72*j+1.12*k+p)
    K.append(4 if v<-.32 and k<2 else col if v>.32 else 5 if k<2 else 6)
   F.append((T,n+1+(L-2)*N+q,n+1+(L-2)*N+j));K.append(col)
 for i,(x,y,H,r,p) in enumerate(D):
  rng=Random(51644+i)
  g=ground(x,y); W=[[],[],[]];L=[[],[],[]];pts=[]
  for k in range(5):
   tube(W,rootpath(i,k),[r*(.56*(1-j/11)**1.38+.045) for j in range(12)],12,p+k,'root')
  for k in range(2 if i in (1,3) else 1):
   Hk=H*(1-.20*k)
   a=p+.35+1.45*k; u=1 if k else .58
   def axis(t):
    q=t**1.28
    return Vector((x+(u*cos(a)+.51)*q+.105*sin(6*t+p+k)*t,y+u*sin(a)*q+.11*t*sin(5*t+k+p),g-.084+Hk*t))
   tube(W,[axis(j/24) for j in range(25)],[r*(1-.33*k)*(1-j/24)**1.19+.018 for j in range(25)],17,p+k,'leader')
   pts.append((axis(.955),.66,a))
   for n in range(7 if k==0 else 4):
    t=.54+.058*n+rng.uniform(-.019,.019);q=p+n*2.39996+.21*k
    l=(.56+.53*sin(pi*(n+1)/8))*rng.uniform(.86,1.10)*Hk/6.25
    o=axis(t);delta=Vector((l*cos(q)+.16,l*sin(q),.55+.24*rng.random()))
    w=[o+delta*(v/13)**1.10+Vector((.09*sin(pi*v/13),0,.07*sin(pi*v/13))) for v in range(14)]
    tube(W,w,[r*(.31*(1-j/13)**1.09+.041) for j in range(14)],10,q,'branch')
    pts.append((w[-1],.74+.11*cos(n*1.5+p),q))
    pts.append((w[8]+Vector((-.09*cos(q),.11*sin(q),.19)),.57,q))
  for n,(o,k,q) in enumerate(pts):
   for j in range(3 if n else 5):
    a=q+2*pi*j/(3 if n else 5)+rng.uniform(-.3,.3);l=(.18+.19*rng.random())*H/6
    c=o+Vector((l*cos(a),l*sin(a),rng.uniform(-.21,.20)))
    z=k*rng.uniform(.56,.89)*H/6.0
    col=7 if rng.random()<.12 else (6 if n==0 or rng.random()<.42 else 5)
    clump(L,c,z*rng.uniform(.82,1.04),z*rng.uniform(.68,.86),z*rng.uniform(.72,1.14),a,rng.uniform(0,2*pi),col)
  mesh(f'Aspen {i+1} pale stems and rooted feet',W);mesh(f'Aspen {i+1} open tiered crown',L)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==10
 W=bvh([o for o in obs if 'pale stems' in o.name],R);N=bvh(obs,R)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-7,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co
   assert -149.0<x<-125.3 and -46.8<y<-30.75 and 19.0<z<34.5,(o.name,tuple(v.co))
 roots=space=buffer=0
 for i,(x,y,H,r,p) in enumerate(D):
  for j in range(5):
   for a,b,z in rootpath(i,j):
    g=ground(a,b)
    q=W((a,b,g-.46),(0,0,1),.54)
    assert q and q[0][2]<g+.013,(i,j,a,b,z,g,q)
    roots+=1
  for j in range(24):
   t=j*pi/12
   for rad in (.25,.69,1.18,1.53):
    a=x+rad*cos(t);b=y+rad*sin(t);g=ground(a,b)
    q=E((a,b,g+.027),(0,0,1),H+.95)
    assert not q,(i,a,b,q)
    space+=1
 for j in range(55):
  for k in range(7):
   x=-147.25+.375*j;y=-31.35+.166*k
   assert not N((x,y,34.6),(0,0,-1),16),(x,y)
   buffer+=1
 return dict(stage='S516',sapling_and_young_aspen_count=len(D),closed_mesh_batches=len(obs),ground_root_checks=roots,older_plant_separation_probes=space,open_north_meadow_margin_probes=buffer,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S516 West lee aspen succession']='Five slender young aspens link the alder and birch stand to the open lee meadow, without filling the northern meadow break.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
