"""S494 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S494 | '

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
from math import sin,cos,pi,sqrt,tau
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-171,-145),(-86,-60),(12,34))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
def ground(x,y):
 a=G((x,y,33),(0,0,-1),23)
 assert a,(x,y);return a[0][2]
def A(x,y,z):return Vector((x,y,z))
def offsets(j,cx,cy,rx,ry,Y,L):
 r=Random(j+494)
 Q=[];tries=0
 while len(Q)<L:
  tries+=1;assert tries<5000
  t=r.uniform(0,tau);v=sqrt(r.random())
  u=rx*v*cos(t);w=ry*v*sin(t)
  x=cx+u*cos(Y)-w*sin(Y);y=cy+u*sin(Y)+w*cos(Y)
  if any((a-x)**2+(b-y)**2<.42**2 for a,b,*_ in Q):continue
  h=r.uniform(.90,1.72)*(.90+.13*(1-v));phase=r.uniform(0,tau);color=r.randrange(4)
  Q.append((x,y,h,phase,color))
 return Q
def materials():
 M=[]
 for n,col,rough in [
 ('Dark roots and stems',(.103,.186,.071),.85),('Bronze leaf veins',(.26,.32,.11),.83),('Leaf upper sage',(.194,.342,.124),.81),('Leaf upper shaded',(.149,.273,.119),.86),('Leaf lower pale',(.291,.379,.194),.87),('Spring salmon buds',(.476,.226,.220),.77),('Rose-quartz outer bells',(.606,.230,.338),.77),('Wine outer bells',(.469,.135,.270),.78),('Lilac outer bells',(.475,.255,.458),.78),('Warm milk petal edges',(.738,.505,.479),.79),('Petal throat cream',(.783,.635,.510),.81),('Deep flecked throat',(.239,.078,.162),.80)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.use_nodes=True
  T=m.node_tree;bs=T.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
  C=T.nodes.new('ShaderNodeTexCoord');H=T.nodes.new('ShaderNodeTexNoise');H.inputs['Scale'].default_value=76;H.inputs['Detail'].default_value=2.6
  V=T.nodes.new('ShaderNodeValToRGB')
  for e,k in zip(V.color_ramp.elements,(.78,1.14)):e.color=(*(v*k for v in col),1)
  T.links.new(C.outputs['Object'],H.inputs['Vector']);T.links.new(H.outputs['Fac'],V.inputs[0]);T.links.new(V.outputs[0],bs.inputs['Base Color']);M.append(m)
 return M
class Batch:
 def __init__(self):self.V=[];self.F=[];self.K=[]
 def loft(self,rings,cs,ends=(0,0)):
  N=len(rings[0]);q=len(rings);o=len(self.V);self.V.extend(sum(rings,[]))
  self.F.append(tuple(o+r for r in reversed(range(N))));self.K.append(ends[0])
  for j in range(q-1):
   for i in range(N):
    k=(i+1)%N;a=o+j*N
    self.F.append((a+i,a+k,a+k+N,a+i+N));self.K.append(cs(j,i) if callable(cs) else cs)
  self.F.append(tuple(o+(q-1)*N+i for i in range(N)));self.K.append(ends[1])
 def tube(self,p,rad,col,N=8):
  R=[]
  for i,(X,d) in enumerate(zip(p,rad)):
   u=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
   v=u.cross(A(0,1,0) if abs(u.y)<.85 else A(1,0,0)).normalized();w=u.cross(v)
   R.append([X+d*(cos(tau*k/N)*v+sin(tau*k/N)*w) for k in range(N)])
  self.loft(R,col,(col,col))
 def leaf(self,p,len0,width,heading,up,col,phase):
  D=A(cos(heading),sin(heading),0);T=A(-sin(heading),cos(heading),0)
  V=[];N=19;M=8
  for layer in (-1,1):
   for i in range(N+1):
    t=i/N
    q=p+D*(len0*t)+A(0,0,up*t+.09*sin(pi*t))
    span=width*(.035+.965*sin(pi*t)**.68)*(1+.085*cos(i*pi))
    for k in range(M+1):
     u=k*2/M-1
     V.append(q+T*(span*u)+A(0,0,-abs(u)*span*.39+.014*sin(u*3+i*.8+phase)*u+layer*.0016))
  Q=(N+1)*(M+1);F=[];K=[]
  for j in range(N):
   for k in range(M):
    a=j*(M+1)+k;f=(a,a+1,a+M+2,a+M+1)
    F.extend((f,tuple(i+Q for i in f[::-1])));K.extend((4,1 if k==4 and j<12 else col))
  edge=list(range(M+1))+[j*(M+1)+M for j in range(1,N+1)]+[N*(M+1)+i for i in range(M-1,-1,-1)]+[j*(M+1) for j in range(N-1,0,-1)]
  for x,y in zip(edge,edge[1:]+edge[:1]):F.append((x,x+Q,y+Q,y));K.append(col)
  a=len(self.V);self.V.extend(V);self.F.extend(tuple(i+a for i in f) for f in F);self.K.extend(K)
 def flower(self,p,u,length,w,col,phase):
  N=18;v=u.cross(A(0,0,1)).normalized();q=u.cross(v)
  # Bell shell turns at rim and returns down to the sealed throat.
  rings=[]
  for j,(t,r) in enumerate([(0,.16),(.12,.35),(.34,.57),(.65,.81),(.86,.99),(1,1.03),(.99,.88),(.85,.82),(.65,.62),(.35,.41),(.15,.18)]):
   R=[]
   for k in range(N):
    d=tau*k/N
    harm=cos(5*d+phase)*.08*sin(pi*t/2)+.030*cos(3*d)
    lip=(.032*cos(5*d+phase)+.02*cos(2*d))*min(1,(t/.85)**4)
    R.append(p+u*((t+lip)*length)+w*r*(1+harm)*(v*cos(d)+q*sin(d)*1.03)+A(0,0,-.065*t*t))
   rings.append(R)
  def material(j,k):
   if j==0:return 5
   if j<5:return 9 if j==4 and (k+2)%5<2 else col
   if j<8:return 11 if j>5 and (k*7+j*4+int(phase*20))%13 in (1,3) else 10
   return 11 if (j%3==0 or k%5==0) else 9
  self.loft(rings,material,(5,11))
 def object(self,name,C,M):
  m=bpy.data.meshes.new(P+name);m.from_pydata(self.V,[],self.F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,self.K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(P+name,m);C.objects.link(o);return o
drifts=[(-164.45,-77.0,2.10,1.28,-.38,13),(-157.03,-78.0,2.05,1.12,.29,12),(-150.93,-76.12,2.07,1.27,.36,13)]
def data(j):return offsets(j,*drifts[j])
def build():
 C=bpy.data.collections.new(P+'Foxglove constellations above the lee hollow');S.collection.children.link(C);M=materials()
 for j in range(len(drifts)):
  stems=Batch();leaf=Batch();flower=Batch()
  for k,(x,y,h,phi,c) in enumerate(data(j)):
   r=Random((k+1)*876+493*j)
   z=ground(x,y)
   a=A(cos(.27+phi*.2),sin(.27+phi*.2),0)
   a2=A(-a.y,a.x,0)
   start=A(x,y,z)
   def path(t):
    return start+(a*.17*t*t+a2*.048*sin(pi*t)*t)*h+A(0,0,h*t)
   q=[start+A(0,0,-.096)]+[path(i/22) for i in range(23)]
   rr=[.019]+[.017-.0129*i/22 for i in range(23)]
   stems.tube(q,rr,0,9)
   for i in range(7):
    p=start+A(0,0,.044+.016*i)
    a0=phi+i*2.39996+r.uniform(-.17,.17)
    l=r.uniform(.25,.48)*(h/1.45)**.55;w=r.uniform(.034,.067)
    leaf.leaf(p,l,w,a0,.060+.017*i,2+(i%3==1),phi+r.uniform(-1,1))
   for i in range(3):
    t=.25+.084*i;a0=phi+1.94*i
    leaf.leaf(path(t),.142+r.random()*.065,.025,a0,.040+i*.005,2,phi)
   for b in range(12):
    t=.49+.0386*b;p=path(t);a0=phi+b*.79-.37*sin(b*1.2+phi)
    u=A(cos(a0),sin(a0),-.29-.08*sin(b)).normalized()
    L=(.139-.068*b/11)*r.uniform(.83,1.13)*(h/1.46)**.48
    ss=p+u*(.024+r.random()*.012)+A(0,0,.010)
    stems.tube([p,p.lerp(ss,.55)+A(0,0,.009),ss],[.0051,.0041,.0022],0,7)
    flower.flower(ss,u,L,.033*(1-.51*b/11)*r.uniform(.89,1.11),[6,7,8,6][c],phi+.347*b)
   for i in range(3):
    t=.938+.025*i
    U=A(cos(phi+i),sin(phi+i),.57).normalized()
    flower.flower(path(t),U,.053-i*.012,.012-i*.0011,5,phi)
  for suffix,B in [('rooted stem frames',stems),('rippled basal and stem leaves',leaf),('open speckled bells and closed-height buds',flower)]:
   B.object(f'Drift {j+1} | {suffix}',C,M)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==9,len(obs)
 Anew=bvh(obs,R)
 tree=bvh([o for o in old if o.name.startswith(('S129 |','S450 |','S268 |')) and any(w in o.name for w in ('branchwood','grown branch frame','russet limbs'))],R)
 cross=clear=0
 for j in range(len(drifts)):
  stem=bpy.data.objects[P+f'Drift {j+1} | rooted stem frames']
  T=bvh([stem],R)
  for x,y,h,phi,c in data(j):
   z=ground(x,y)
   a=T((x,y,z-.16),(0,0,1),.15)
   assert a and abs(a[0][2]-(z-.096))<.004,(j,x,y,a)
   for t in range(9):
    k=tree((x+.21*cos(tau*t/9),y+.21*sin(tau*t/9),z-.04),(0,0,1),h+.09)
    assert not k,(j,x,y,k)
    cross+=1
 for a,b,c,d in ((-171,-167.05,-84,-62),(-161.55,-159.85,-83,-72),(-154.39,-153.51,-81,-73.0)):
  for i in range(13):
   for j in range(39):
    x=a+(b-a)*i/12;y=c+(d-c)*j/38
    assert not Anew((x,y,26),(0,0,-1),14),(x,y)
    clear+=1
 faces=0
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>.001 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  faces+=len(bm.faces);bm.free()
 return dict(stage='S494',foxglove_clumps=3,rooted_stems=sum(len(data(j)) for j in range(3)),modeled_bell_shells=sum(len(data(j)) for j in range(3))*15,closed_mesh_batches=9,old_tree_clearance_probes=cross,clear_dell_and_glade_probes=clear,display_faces=faces,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S494 Woodland foxglove drifts']='Three distinct pockets above the west lee hollow, mottled pink and violet bell flowers nestled between the established alder and pine stems, with clear breaks.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
