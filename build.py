"""S502 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S502 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]); verify='verify' in sys.argv
R=((-190,-166),(139,152),(34,57))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
O=bvh([o for o in old if not o.name.startswith('V002 | western headland')],R)
def ground(x,y):
 q=G((x,y,56),(0,0,-1),22);assert q,(x,y);return q[0][2]
D=[(-187.6,-181.48,147.85,1.36,.76,1.3),(-178.68,-167.58,147.98,1.45,.91,3.2)]
def surf(k,t,u):
 a,b,c,w,h,p=D[k];f=sin(pi*t)**.7
 x=a+(b-a)*t
 y=c+.54*sin(4.1*t+p)+.17*sin(13*t+p)+u*w*(.28+.72*f)
 g=ground(x,y)
 crest=f*(1-u*u)**1.22
 v=h*(.82+.19*sin(16*t+p)+.07*sin(42*t+u*4))*crest-.035
 return x,y,g,v
def build():
 C=bpy.data.collections.new(P+'North glade | wind-cut heath shoulders');S.collection.children.link(C)
 M=[]
 for name,c in [('Heather peat',(.257,.196,.139)),('Weathered bronze duff',(.342,.316,.225)),('Crowberry green',(.253,.341,.151)),('Moor grass',(.370,.398,.253)),('Stone seam',(.346,.355,.316)),('Wine heath',(.390,.217,.308)),('Lilac heath',(.522,.324,.449)),('Heath twigs',(.304,.265,.165)),('Young gold tips',(.477,.422,.214)),('Undisturbed ground transition',(.318,.349,.267))]:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*c,1);m.use_nodes=True
  s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=m.diffuse_color;s.inputs['Roughness'].default_value=.93;M.append(m)
 def mesh(n,V,F,K):
  n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();o=bpy.data.objects.new(n,m);C.objects.link(o)
 N=106;B=30
 for k in range(2):
  V=[];F=[];K=[]
  for i in range(N+1):
   for j in range(B+1):
    x,y,g,h=surf(k,i/N,2*j/B-1);V.append((x,y,g+h))
  L=len(V);V.extend((x,y,ground(x,y)-.29) for x,y,z in V.copy())
  for i in range(N):
   for j in range(B):
    a=i*(B+1)+j;f=(a,a+B+1,a+B+2,a+1);F.extend([f,tuple(L+b for b in f[::-1])])
    q=sin(i*.125+j*.33)+.48*sin(i*.53-j*.79)+.22*sin(i*1.26+j*.44)
    fade=min(i/N,1-i/N,j/B,1-j/B);margin=.058+.035*sin(j*.47+i*.23)+.024*sin(i*.52-j*.58)
    K.extend([9 if fade<margin else (4 if j>=24 and q<-.27 else (2 if q>.41 else (3 if q>.20 else (0 if q<-.7 else 1)))),0])
  for i in range(N):
   for j in (0,B):
    a=i*(B+1)+j;F.append((a,a+L,a+L+B+1,a+B+1));K.append(0)
  for i in (0,N):
   for j in range(B):
    a=i*(B+1)+j;F.append((a,a+1,a+L+1,a+L));K.append(0)
  mesh(f'Scalloped peat shoulder {k+1}',V,F,K)
  V,F,K=[],[],[];rng=Random(50208+k)
  def sprig(x,y,z,L,H,A,f):
   v=(cos(A),sin(A));w=(-v[1],v[0]);n=len(V)
   for j in range(5):
    t=j/4;xc=x+L*t**1.16*v[0];yc=y+L*t**1.16*v[1];zc=z+H*(1.61*t-.69*t*t)
    r=.004+(.014 if f else .009)*sin(pi*t)**.8
    for l in range(4):
     a=pi*l/2+.37;V.append((xc+r*(w[0]*sin(a)+.53*v[0]*cos(a)),yc+r*(w[1]*sin(a)+.53*v[1]*cos(a)),zc-r*.78*cos(a)))
   F.append(tuple(n+l for l in range(3,-1,-1)));K.append(7)
   for j in range(4):
    for l in range(4):
     a=n+4*j+l;b=n+4*j+(l+1)%4;F.append((a,b,b+4,a+4));K.append(f if j>=1 else 7)
   F.append(tuple(n+16+l for l in range(4)));K.append(f)
  groups=[(.15,.28,35),(.31,.61,96),(.66,.94,92)] if k else [(.13,.37,57),(.40,.60,49),(.66,.90,68)]
  for a,b,n in groups:
   for i in range(n):
    t=rng.uniform(a,b);u=max(-.81,min(.81,rng.gauss(.44*sin(26*t+1.4*k),.15)))
    x,y,g,h=surf(k,t,u)
    for j in range(6):
     z=g+h-.025
     f=rng.choice((5,5,6,2,3,8));sprig(x,y,z,rng.uniform(.11,.24),rng.uniform(.095,.21),.45*j+rng.uniform(-.4,.4),f)
  mesh(f'Wind-laid heather and crowberry {k+1}',V,F,K)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==4
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  assert all(-188<v.co.x<-167.26 and 145.5<v.co.y<150.1 for v in o.data.vertices),o.name
 H=bvh(obs,R);T=bvh([o for o in obs if 'Scalloped' in o.name],R)
 seat=crest=oldclear=gap=0
 for k in range(2):
  for i in range(2,100,2):
   for u in (-.94,-.70,-.42,0,.42,.70,.94):
    x,y,z,h=surf(k,i/100,u);hi=T((x,y,z+1.25),(0,0,-1),1.6);lo=T((x,y,z-.47),(0,0,1),.36)
    assert hi and lo and abs(hi[0][2]-z-h)<.072 and lo[0][2]<z-.18,(x,y,z,h,hi,lo)
    seat+=1;crest+=h>.20
    q=O((x,y,z+.024),(0,0,1),1.16)
    assert not q,(x,y,q)
    oldclear+=1
 for i in range(22):
  for j in range(39):
   assert not H((-181.39+i*.121,143.3+j*.19,56),(0,0,-1),22),(i,j)
   gap+=1
 return dict(stage='S502',peat_shoulders=2,heath_clumps=397,open_glade_window_m=2.6,old_bedding_probes=seat,exposed_surface_probes=crest,existing_feature_probes=oldclear,open_glade_probes=gap,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S502 North glade terraces']='Twin scalloped wind-cut peat shoulders with bronze duff and mauve heath, behind existing hazels. Glade window and earlier rock folds preserved.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
