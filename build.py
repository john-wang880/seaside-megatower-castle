"""S486: needle terraces on the south side of the west woodland approach."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S486 | '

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
R=((-117,-85),(25,42),(21,35))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
route=bvh([o for o in old if o.name.startswith(('S104 | exact retained','V023 candidate | terrain-conforming','V009 | nine broad','V009 | terrain-following','S110 | woodland landing'))],R)
def ground(x,y):
 h=G((x,y,33.8),(0,0,-1),12.8);assert h,(x,y);return h[0][2]
D=[(-112.8,-99.5,31.0,1.31,.48,.8),(-110.4,-99.6,33.32,.99,.36,1.7),(-107.8,-98.5,28.69,1.06,.31,3.2)]
def terrain(k,t,u):
 x0,x1,y,w,h,p=D[k];x=x0+(x1-x0)*t
 s=sin(pi*t)**.68
 width=w*(.58+.49*s+.11*sin(11*t+p))
 y+=.51*sin(4*t+p)+.18*sin(13*t+p)+u*width
 z=ground(x,y)
 a=h*s*(cos(u*pi/2)**1.17)*(1+.18*sin(17*t+p))-.025
 a+=.035*s*sin(54*t+u*6+p)*cos(pi*u/2)
 return x,y,z,a
def build():
 C=bpy.data.collections.new(P+'West woods | needle banks and nursewood');S.collection.children.link(C);M=[]
 for n,c in [('Needle duff',(.340,.247,.130)),('Ocher beech litter',(.474,.315,.155)),('Dark soil beneath roots',(.232,.206,.147)),('Low woodland moss',(.315,.396,.223)),('Moist chestnut bark',(.220,.145,.095)),('Silver split sapwood',(.481,.370,.233)),('Mossy bark plate',(.297,.363,.219)),('Young ochre fern',(.396,.468,.218)),('Blue green fern',(.233,.366,.218)),('Stem ochre',(.406,.306,.144))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.91;M.append(m)
 def mesh(n,V,F,K):
  n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();o=bpy.data.objects.new(n,m);C.objects.link(o)
 def tube(V,F,K,points,radii,segments,m,caps=None,phase=0):
  start=len(V)
  for i,(q,r) in enumerate(zip(points,radii)):
   v=Vector(q);g=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])).normalized()
   U=g.cross(Vector((0,0,1))).normalized()
   if U.length<.1: U=g.cross(Vector((0,1,0))).normalized()
   W=g.cross(U).normalized()
   for j in range(segments):
    a=j*2*pi/segments;rr=r*(1+.082*sin(3*a+phase)+.044*sin(7*a+i*.22))
    V.append(tuple(v+rr*(U*cos(a)+W*sin(a))))
  L=len(points);F.append(tuple(start+j for j in range(segments-1,-1,-1)));K.append(m if caps is None else caps)
  for i in range(L-1):
   for j in range(segments):
    s=start+i*segments;q=(j+1)%segments;F.append((s+j,s+q,s+q+segments,s+j+segments));K.append(m if caps is None else (6 if sin(j*1.4+i*.12+phase)>.52 else 4))
  F.append(tuple(start+(L-1)*segments+j for j in range(segments)));K.append(m if caps is None else caps)
 N=115;B=26
 for k in range(3):
  V=[];F=[];K=[]
  for i in range(N+1):
   for j in range(B+1):
    x,y,z,a=terrain(k,i/N,2*j/B-1);V.append((x,y,z+a))
  L=len(V);V.extend((x,y,ground(x,y)-.24) for x,y,z in V.copy())
  for i in range(N):
   for j in range(B):
    a=i*(B+1)+j;Q=(a,a+B+1,a+B+2,a+1);F.extend([Q,tuple(L+b for b in Q[::-1])])
    q=sin(i*.18+j*.34)+.56*sin(i*.38-j*.74)+.22*sin(i*1.14+j*.53)
    K.extend([3 if q>.66 else (1 if q<-.5 else 0),2])
  for i in range(N):
   for j in (0,B):
    a=i*(B+1)+j;F.append((a,a+L,a+L+B+1,a+B+1));K.append(2)
  for i in (0,N):
   for j in range(B):
    a=i*(B+1)+j;F.append((a,a+1,a+L+1,a+L));K.append(2)
  mesh(f'Continuous contour fan {k+1}',V,F,K)
  # Short rotting stems follow the duff rather than crossing the path.
  A=[(.24,.68),(.48,.82),(.22,.61)][k];p=[];rad=[];V=[];F=[];K=[]
  for i in range(18):
   u=i/17;t=A[0]+(A[1]-A[0])*u
   x,y,z,a=terrain(k,t,.42-.43*u+.10*sin(u*9))
   r=(.146+.027*k)*(1-.43*u)*(1+.095*sin(15*u));p.append((x,y,z+a+.61*r));rad.append(r)
  tube(V,F,K,p,rad,17,4,5,phase=k)
  for i in (4,9,13):
   x,y,z=p[i];s=(-1)**i
   tube(V,F,K,[(x,y,z),(x+.19,y+.19*s,z+.13),(x+.40,y+.27*s,z+.18)],[rad[i]*.49,.038,.015],9,4,5,k+i)
  mesh(f'Grounded split nursewood {k+1}',V,F,K)
  V=[];F=[];K=[];rng=Random(48601+k)
  # Fern groups are irregular islands beside the wood, not a regimented fringe.
  for a,b,n in ((.12,.24,8),(.30,.49,16),(.64,.79,11),(.84,.94,7)):
   for j in range(n):
    t=a+(b-a)*(j+rng.uniform(.08,.92))/n
    x,y,z,h=terrain(k,t,rng.uniform(-.65,-.21));z+=h-.013
    phase=rng.uniform(0,2*pi)
    for f in range(5):
     A=phase+f*2.39;u,v=cos(A),sin(A);length=rng.uniform(.22,.43);ht=rng.uniform(.23,.46)
     def node(q):return (x+u*length*q**1.43,y+v*length*q**1.43,z+ht*(1.74*q-1.05*q*q))
     points=[node(q/8) for q in range(9)]
     tube(V,F,K,points,[.0053*(1-.92*q/8) for q in range(9)],4,9)
     for j in range(2,8):
      q=j/8;X,Y,Z=node(q);g=.105*sin(pi*q)**.8
      for s in (-1,1):
       t=g*s
       tube(V,F,K,[(X,Y,Z),(X-v*t*.55+u*.035,Y+u*t*.55+v*.035,Z+.007),(X-v*t+u*.059,Y+u*t+v*.059,Z+.014)],[.0045,.009*(1-.39*q),.0012],4,7 if f==0 else 8)
  mesh(f'Rooted fern colonies {k+1}',V,F,K)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==9
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert -113<x<-98.3 and 26.8<y<34.96 and 25<z<31.5,(o.name,tuple(v.co))
 H=bvh(obs,R);T=bvh([o for o in obs if 'contour fan' in o.name],R)
 a=b=c=0
 for k in range(3):
  for i in range(1,100):
   t=i/100
   for u in (-.86,-.52,-.2,.18,.55,.86):
    x,y,z,h=terrain(k,t,u)
    hi=T((x,y,z+.95),(0,0,-1),1.3);lo=T((x,y,z-.34),(0,0,1),.28)
    assert hi and lo and hi[0][2]>=z+h-.034 and lo[0][2]<z-.14,(k,i,u,hi,lo);a+=1
    rr=route((x,y,33.8),(0,0,-1),12.8)
    assert not rr or rr[0][2]<lo[0][2]-.055 or rr[0][2]>z+1.5,(x,y,rr);b+=1
 for i in range(77):
  x=-113+i*.34
  for j in range(18):
   y=35.05+.27*j
   assert not H((x,y,33.8),(0,0,-1),12.8),(x,y);c+=1
 return dict(stage='S486',continuous_needle_banks=3,nursewood_stems=3,rooted_fern_clusters=126,bearing_probes=a,existing_route_separation_probes=b,free_approach_probes=c,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S486 West woodland needle banks']='Three low drifts of needle duff, root-bearing nursewood and fern islands below the west stair approach. Original ground, stair shoulder and paths unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
