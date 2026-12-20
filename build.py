"""S506 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S506 | '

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
R=((-127,-114.15),(12.8,25.3),(24.5,40.1))
old=[o for o in S.objects if not o.name.startswith(P)]
base='V002 | western headland'
G=bvh([o for o in old if o.name.startswith(base)],R)
E=bvh([o for o in old if not o.name.startswith(base) and (' wood' in o.name.lower() or 'trunk' in o.name.lower() or 'foot' in o.name.lower())],R)
D=[(-122.8,20.66,6.83,.42,1.2),(-118.55,20.44,5.62,.36,2.9),(-121.66,16.4,4.88,.32,4.7)]
def ground(x,y):
 r=G((x,y,38.5),(0,0,-1),14);assert r,(x,y);return r[0][2]
def rootpath(i,j):
 x,y,h,r,p=D[i];q=p+j*pi/3+.12*sin(j*7+p);g=ground(x,y);L=(1.15+.31*sin(j*3+p))*(h/6.1)
 ans=[]
 for n in range(10):
  t=n/9
  a=x+L*t*cos(q+.27*t);b=y+L*t*sin(q+.27*t)
  ans.append((a,b,ground(a,b)+r*.63*(1-t)**1.3-.028))
 return ans
def build():
 C=bpy.data.collections.new(P+'West lee | old oak stools');S.collection.children.link(C);M=[]
 for n,c in [('Split crevice bark',(.187,.143,.103)),('Copper-grey ridge bark',(.315,.252,.173)),('Old root moss',(.301,.362,.201)),('Exposed old wood',(.416,.335,.220)),('Deep crown inner leaves',(.167,.262,.115)),('Satin oak green',(.271,.385,.172)),('Young upper foliage',(.389,.484,.231)),('Copper tips',(.486,.374,.161)),('Leaf stalk',(.323,.281,.122))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.89;M.append(m)
 def mesh(n,Q):
  V,F,K=Q;n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();o=bpy.data.objects.new(n,m);C.objects.link(o)
 def tube(Q,points,radii,seg,phase,root=False):
  V,F,K=Q;n=len(V)
  for i,(q,r) in enumerate(zip(points,radii)):
   q=Vector(q);d=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])).normalized();U=d.cross(Vector((0,1,0))).normalized()
   if U.length<.14:U=d.cross(Vector((1,0,0))).normalized()
   W=d.cross(U).normalized()
   for j in range(seg):
    a=j*2*pi/seg;rr=r*(1+.179*sin(5*a+phase+.11*i)+.09*sin(3*a+i*.24)+.048*cos(9*a-i*.15))
    V.append(tuple(q+rr*(U*cos(a)+W*sin(a))))
  F.append(tuple(n+i for i in range(seg)));K.append(3)
  for i in range(len(points)-1):
   for j in range(seg):
    a=n+i*seg+j;b=n+i*seg+(j+1)%seg
    F.append((a,b,b+seg,a+seg));q=sin(j*1.88+phase+.26*i)+.56*sin(j*4.82-i*.18)
    K.append(2 if root and q>.77 else (0 if q<-.20 else 1))
  F.append(tuple(n+(len(points)-1)*seg+i for i in range(seg)));K.append(3)
 def mass(Q,c,sx,sy,sz,az,p,shade):
  V,F,K=Q;n=len(V);N=13;L=6
  ux,uy=cos(az),sin(az);vx,vy=-uy,ux;X,Y,Z=c
  V.append((X+.10*uy,Y-.10*ux,Z-sz*.93))
  for k in range(1,L):
   h=-cos(pi*k/L);f=sin(pi*k/L)
   for j in range(N):
    a=j*2*pi/N+.19*sin(k*.91+p+j*.71)
    l=f*(1+.14*cos(3*a+p)+.11*sin(6*a-k*.73)+.065*sin(9*a+p*.8))
    dx=sx*l*cos(a);dy=sy*l*sin(a);s=sz*(h+.11*sin(3*a+p)*f+.062*cos(7*a+k))
    V.append((X+dx*ux+dy*vx,Y+dx*uy+dy*vy,Z+s))
  top=len(V);V.append((X-.12*uy,Y+.12*ux,Z+sz))
  for j in range(N):
   k=(j+1)%N;F.append((n,n+1+j,n+1+k));K.append(4)
   for u in range(L-2):
    a=n+1+u*N+j;b=n+1+u*N+k
    F.append((a,b,b+N,a+N));v=sin(j*.92+u*.81+p)
    K.append(4 if u==0 and v<.6 else (shade if v>.64 else 5 if v>.04 or u==0 else 6))
   a=n+1+(L-2)*N+j;b=n+1+(L-2)*N+k;F.append((top,b,a));K.append(shade)
 for j,(x,y,H,r,p) in enumerate(D):
  g=ground(x,y);rng=Random(50631+j); W=[[],[],[]]; C0=[[],[],[]]
  for k in range(6):
   root=rootpath(j,k)
   tube(W,root,[r*(.63*(1-t/9)**1.19+.042) for t in range(10)],13,p+k,True)
  n=4 if j==0 else 3
  tips=[]
  for k in range(n):
   a=p+k*pi*2/n;Hx=H*(1-.11*k)
   def axis(t):
    w=t**1.39
    return (x+(.39*H/6)*w+.91*w*cos(a)+.125*sin(t*7+k)*t,y+.76*w*sin(a)+.15*t*sin(t*6+p),g-.071+Hx*t)
   tube(W,[axis(i/15) for i in range(16)],[r*(.91 if k==0 else .72)*(1-i/15)**1.09+.021 for i in range(16)],17,p+k)
   tips.append((axis(.91),a,Hx))
   for b in range(3):
    t=.46+(.126*b)+.034*sin(k+p+b*4);o=Vector(axis(t));q=a+.91*(b-1)+.18*sin(p+b)
    l=(.87+.30*rng.random())*(H/6)
    X=Vector((l*cos(q)+.19,l*sin(q),.57+.33*rng.uniform(.25,1)))
    pts=[tuple(o+X*(v/10)**1.1+Vector((.21*sin(pi*v/10),-.065*sin(pi*v/10),.25*sin(v*pi/10)))) for v in range(11)]
    tube(W,pts,[r*(.31*(1-i/10)**1.07+.024) for i in range(11)],11,q)
    tips.append((pts[-1],q,Hx))
  for i,(pt,a,Hx) in enumerate(tips):
   for k in range(8):
    u=2*pi*k/8+rng.uniform(-.26,.26);Rr=rng.uniform(.24,.77)*(H/6)
    X=pt[0]+.26+Rr*cos(u);Y=pt[1]+Rr*sin(u)*.80;Z=pt[2]+rng.uniform(-.21,.34)
    size=(H/6)*rng.uniform(.44,.87)
    mass(C0,(X,Y,Z),size*rng.uniform(1.0,1.21),size*rng.uniform(.69,1.12),size*rng.uniform(.48,.71),a+.34,rng.uniform(0,2*pi),rng.choice((5,5,5,6,6,6,7)))
  mesh(f'Fused woodland stool and outward roots {j+1}',W)
  mesh(f'Layered salt-sheared oak crown {j+1}',C0)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==6
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert -126.45<x<-114.16 and 12.9<y<24.135 and 26.2<z<37.2,(o.name,tuple(v.co))
 H=bvh(obs,R);W=bvh([o for o in obs if 'woodland stool' in o.name],R)
 roots=separ=opening=0
 for i,(x,y,Ht,r,p) in enumerate(D):
  for k in range(6):
   for index,(X,Y,Z) in enumerate(rootpath(i,k)):
    g=ground(X,Y);lo=W((X,Y,g-.44),(0,0,1),.48)
    assert lo and lo[0][2]<g+.014,(i,k,index,X,Y,Z,g,lo)
    assert not E((X,Y,g+.015),(0,0,1),Ht+.75),(i,k,index,X,Y)
    roots+=1
  for qt in range(24):
   t=qt*2*pi/24
   for radius in (.45,.85,1.24,1.56):
    q=E((x+radius*cos(t),y+radius*sin(t),ground(x+radius*cos(t),y+radius*sin(t))),(0,0,1),Ht+.7)
    assert not q,(i,radius,t,q)
    separ+=1
 for i in range(55):
  for j in range(12):
   x=-125.1+i*.199;y=24.14+j*.093
   assert not H((x,y,39.5),(0,0,-1),15),(x,y)
   opening+=1
 return dict(stage='S506',coppiced_oak_stools=3,rooted_buttress_branches=18,terrain_root_probes=roots,old_stem_separation_probes=separ,preserved_north_break_probes=opening,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S506 West lee coppice']='Three rooted oak stools at the former open forest edge, with upward regrowth and low outward crowns; older conifers, slope and north stair-side break kept.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
