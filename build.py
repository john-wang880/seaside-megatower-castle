"""S490: north headland wind-laid hazel understorey."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S490 | '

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
from math import sin,cos,pi,sqrt
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-188,-170),(135,150),(39,57))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
oldplants=bvh([o for o in old if o.name.startswith(('S416 |','S246 |','S88 | tree '))],R)
def ground(x,y):
 h=G((x,y,56),(0,0,-1),16.95);assert h,(x,y);return h[0][2]
trees=[(-183.80,139.81,1.42),(-182.57,141.25,1.63),(-184.16,142.80,1.28),(-181.92,143.29,1.46),
       (-177.23,141.07,1.34),(-175.82,141.58,1.47),(-174.34,143.12,1.52),(-176.36,144.48,1.19)]
def build():
 C=bpy.data.collections.new(P+'North headland | low hazel edge');S.collection.children.link(C);M=[]
 for n,c,r in [('Mottled warm bark',(.232,.174,.106),.88),('Pale younger stems',(.354,.273,.161),.84),('Leaf interior dark green',(.194,.293,.121),.85),('Leaf satin moss',(.302,.408,.174),.82),('Leaf yellow-green',(.448,.487,.202),.83),('Leaf copper tips',(.536,.341,.144),.88),('Ginger leaf vein',(.566,.416,.202),.88),('Darker sheltered foliage',(.222,.340,.142),.87)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;M.append(m)
 def pack(n,V,F,K):
  n=P+n;me=bpy.data.meshes.new(n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free();o=bpy.data.objects.new(n,me);C.objects.link(o)
 for i,(x,y,H) in enumerate(trees):
  g=ground(x,y);rng=Random(49033+i);wood=[[],[],[]];leaves=[[],[],[]]
  def tube(pts,radii,n,j):
   V,F,K=wood;off=len(V)
   for l,(p,r) in enumerate(zip(pts,radii)):
    ax=(pts[min(l+1,len(pts)-1)]-pts[max(l-1,0)]).normalized()
    u=ax.cross(Vector((0,0,1))).normalized()
    if u.length<.1:u=ax.cross(Vector((0,1,0))).normalized()
    v=ax.cross(u).normalized()
    for s in range(n):
     q=2*pi*s/n;V.append(tuple(p+r*(u*cos(q)+v*sin(q))*(1+.06*cos(3*q+i))))
   F.append(tuple(off+j for j in range(n-1,-1,-1)));K.append(j)
   for l in range(len(pts)-1):
    for s in range(n):
     p=off+l*n;ns=(s+1)%n;F.append((p+s,p+ns,p+n+ns,p+n+s));K.append(j)
   F.append(tuple(off+(len(pts)-1)*n+j for j in range(n)));K.append(j)
  def leaf(p,a,L,W,j):
   V,F,K=leaves;n=len(V)
   U=Vector((cos(a),sin(a),.22*sin(2*a+i))).normalized()
   B=Vector((-sin(a),cos(a),.42*sin(a+i))).normalized()
   Z=U.cross(B).normalized()
   shape=[(-.49,0),(-.34,-.30),(-.14,-.44),(.08,-.50),(.28,-.36),(.49,0),(.26,.34),(.08,.49),(-.16,.42),(-.36,.29)]
   for layer in (-.002,.002):
    V.extend(tuple(p+u*L*U+v*W*B+Z*(layer-.011*abs(v))) for u,v in shape)
    V.append(tuple(p+Z*(layer+.012)))
   for l in range(10):
    k=(l+1)%10
    F.extend([(l+n,k+n,10+n),(k+n+11,l+n+11,21+n),(l+n,l+n+11,k+n+11,k+n)])
    K.extend([j,3 if l<5 else j,2])
  root=Vector((x,y,g-.17))
  for t in range(5):
   a=t*2.4+.34*i;L=.17+.035*t;ex=x+L*cos(a);ey=y+L*sin(a)
   tube([root,Vector((x+.48*L*cos(a),y+.48*L*sin(a),g+.026)),Vector((ex,ey,ground(ex,ey)-.026))],[.041,.027,.007],8,0)
  for s in range(7):
   a=s*2.39996+.51*i;u=Vector((cos(a),sin(a),0));n=Vector((-sin(a),cos(a),0));r=rng.uniform(.48,.84);h=H*rng.uniform(.64,1.0)
   A=Vector((x+.033*cos(a),y+.033*sin(a),g-.105));B=A+.31*r*u+Vector((.14,-.08,.47*h));D=A+r*u+Vector((.35,-.23,h))
   tube([A,A+(B-A)*.48,B,B+(D-B)*.48,D],[.037,.031,.022,.013,.004],8,0 if s%3 else 1)
   for l in range(5):
    b=.18+.16*l;P1=B+(D-B)*b
    sign=(-1)**l
    Q=P1+u*(.18+.10*rng.random())+n*(sign*rng.uniform(.12,.29))+Vector((.10,-.06,rng.uniform(.14,.27)))
    T=P1+(Q-P1)*.52+Vector((0,0,.043))
    tube([P1,T,Q],[.014,.009,.003],6,1)
    for j in range(17):
     v=rng.uniform(.09,1.07);w=Vector((rng.uniform(-.14,.19),rng.uniform(-.14,.15),rng.uniform(-.095,.093)))
     pp=P1+(Q-P1)*v+w
     leaf(pp,a+j*2.39996,rng.uniform(.103,.234),rng.uniform(.066,.148),rng.choices([2,3,4,5,7],[3,6,4,1,5])[0])
  pack(f'Hazel {i+1:02} seated roots and wind-laid forks',*wood)
  pack(f'Hazel {i+1:02} layered cupped leaf fans',*leaves)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==16
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert -185.53<x<-172.5 and 138.2<y<146.1 and 42<z<51.5,(o.name,tuple(v.co))
 low=high=free=0
 for i,(x,y,s) in enumerate(trees):
  g=ground(x,y)
  H=bvh([o for o in obs if f'Hazel {i+1:02} ' in o.name],R)
  for j in range(25):
   t=j*pi*.08
   xx=x+.023*cos(t);yy=y+.023*sin(t);k=H((xx,yy,g-.26),(0,0,1),.45)
   assert k and k[0][2]<g-.014,(i,j,k);low+=1
  for k in range(13):
   xx=x-.7+k*.13
   for j in range(12):
    yy=y-.72+j*.13
    p=H((xx,yy,g+2.4),(0,0,-1),2.7)
    q=oldplants((xx,yy,g+2.4),(0,0,-1),2.7)
    if p and p[0][2]>g+.66:
     assert not q or q[0][2]<g-.12,(i,xx,yy,p,q);high+=1
 H=bvh(obs,R)
 for j in range(52):
  y=137.8+j*.165
  for x in (-180.00,-179.74,-179.51,-179.29):
   g=ground(x,y);assert not H((x,y,g+3),(0,0,-1),3.4),(x,y);free+=1
 assert high>400
 return dict(stage='S490',hazels=8,cupped_leaves=4760,root_checks=low,independent_canopy_samples=high,open_gap_samples=free,existing_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['existing_mesh_digest']
if not verify:
 S['S490 North headland hazel fringe']='Eight low hazels in two loose clumps between the older beech stands, sheared leeward. An open lane through the glade, old trees, ground and outcrops all remain.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
