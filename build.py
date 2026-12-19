"""S478 autumn rowans on the sheltered west glade."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S478 | '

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
from math import pi,sin,cos
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-157,-132),(-9,12),(22,36))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([a for a in old if a.name.startswith('V002 | western headland')],R)
X=[(-152.36,-4.81,4.82),(-148.72,-3.91,5.32),(-144.82,-5.34,4.63),(-139.36,-3.81,5.52),(-135.56,-4.66,4.93)]
def top(x,y):
 q=G((x,y,35),(0,0,-1),12)
 assert q,(x,y)
 return q[0][2]
def build():
 C=bpy.data.collections.new(P+'West erratic glade | cinque autumn rowans');S.collection.children.link(C)
 cols=[('Slate brown bark',(.238,.172,.129)),('Pale weathered lenticels',(.344,.255,.183)),('Dark russet twigs',(.298,.164,.092)),('Muted terracotta autumn leaves',(.501,.268,.119)),('Cider-gold foliage',(.547,.388,.150)),('Olive young foliage',(.342,.414,.184)),('Carmine fruit',(.604,.164,.096)),('Wine-dark fruit',(.421,.113,.085))]
 M=[]
 for n,co in cols:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*co,1);m.use_nodes=True
  s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*co,1);s.inputs['Roughness'].default_value=.89 if 'fruit' not in n else .48
  M.append(m)
 def make(name,v,f,k):
  name=P+name;me=bpy.data.meshes.new(name);me.from_pydata(v,[],f)
  for m in M:me.materials.append(m)
  for p,j in zip(me.polygons,k):p.material_index=j
  B=bmesh.new();B.from_mesh(me);bmesh.ops.recalc_face_normals(B,faces=list(B.faces));B.to_mesh(me);B.free()
  ob=bpy.data.objects.new(name,me);C.objects.link(ob)
 def buf():return([],[],[])
 def skin(B,rings,m,alt=None):
  V,F,K=B;n=len(rings[0]);d=len(rings);b=len(V)
  V.extend(p for rr in rings for p in rr)
  F.extend([tuple(b+k for k in range(n-1,-1,-1)),tuple(b+(d-1)*n+k for k in range(n))]);K.extend([m,m])
  for k in range(d-1):
   for p in range(n):
    j=(p+1)%n;a=b+k*n
    F.append((a+p,a+j,a+j+n,a+p+n));K.append(alt if alt is not None and (p+k*2)%7==1 else m)
 def tube(B,pts,radii,m,n=7,alt=None):
  a=[]
  for i,(p,r) in enumerate(zip(pts,radii)):
   d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
   k=d.cross(Vector((0,0,1)))
   if k.length<.1:k=d.cross(Vector((0,1,0)))
   k.normalize();l=d.cross(k)
   a.append([p+r*(cos(t*2*pi/n)*k+sin(t*2*pi/n)*l) for t in range(n)])
  skin(B,a,m,alt)
 def leaf(B,p,d,s,w,m,side):
  u=d.normalized();v=u.cross(Vector((0,0,1))).normalized()
  k=u.cross(v).normalized()
  r=[]
  for t,f in ((0,.13),(.22,.77),(.48,1),(.73,.61),(1,.058)):
   q=p+u*s*t+k*(.013*sin(pi*t)+side*.018*t)
   r.append([q+v*w*f*cos(j*pi/2)+k*(.0032+.0015*f)*sin(j*pi/2) for j in range(4)])
  skin(B,r,m)
 for j,(x,y,H) in enumerate(X):
  r=Random(478003+j);z=top(x,y);o=Vector((x,y,z));W=buf();F=buf();B=buf()
  def main(t):
   return o+Vector((.48*t*t+.14*sin(t*4.3),(.03-.065*j)*t*t+.17*sin(t*2.3),H*t-.13))
  tube(W,[main(t) for t in (0,.067,.2,.4,.61,.79,.93,1)],[.213,.164,.137,.109,.079,.053,.033,.009],0,11,1)
  for k in range(6):
   a=k*pi/3+r.uniform(-.19,.19);n=Vector((cos(a),sin(a),0));length=r.uniform(.34,.76)
   L=[o+n*d*length for d in (0,.24,.62,1)]
   for p,dh in zip(L,(.145,.058,.013,-.069)):p.z=top(p.x,p.y)+dh
   tube(W,L,[.101,.079,.045,.013],0,8,1)
  for k in range(18):
   t=.33+.034*k;ang=k*2.399+j*.42+r.uniform(-.20,.20);d=Vector((cos(ang),sin(ang),0))
   l=(.55+1.06*sin(pi*(t-.21)/.94))*r.uniform(.68,1.06)
   st=main(t);e=st+d*l+Vector((.115,-.011,r.uniform(.37,.94)))
   m=st.lerp(e,.53)+Vector((.029,0,-.11))
   tube(W,[st,m,e],[.052*(1-t)+.011,.031*(1-t)+.008,.004],0,7,1)
   side=Vector((-d.y,d.x,0))
   for q in range(5):
    s0=.49+.102*q; a=m.lerp(e,(s0-.53)/.47)
    b=a+side*(.26+.17*r.random())*((-1)**q)+d*(.18+.15*r.random())+Vector((.03,0,.25+.17*r.random()))
    tube(W,[a,a.lerp(b,.57),b],[.011,.007,.0025],2,6)
    for n in (0,1,2):
     v=a.lerp(b,.49+.23*n);q1=(b-a).normalized();t1=q1.cross(Vector((0,0,1))).normalized()
     hand=Vector((r.uniform(-.15,.18),r.uniform(-.07,.12),r.uniform(.02,.29)))+q1*r.uniform(.51,1)
     for h in (0,1,2,3):
      for s in (-1,1):
       p=v+hand*(.047*h);g=(hand*.47+s*t1*.83+Vector((0,0,.06))).normalized()
       l0=r.uniform(.078,.119);w0=r.uniform(.018,.030)
       leaf(F,p,g,l0,w0,r.choice((3,3,4,4,5,j%3+3)),s*.5)
     leaf(F,v+hand*.16,hand,.132,.029,r.choice((3,4,5)),0)
    if (k+q+j)%6==0:
     tip=b+Vector((.07,.024,-.15))
     tube(W,[b,b.lerp(tip,.5),tip],[.006,.004,.0025],2,6)
     for h in range(7):
      a=r.uniform(0,2*pi);a1=r.uniform(.030,.128)
      p=tip+Vector((a1*cos(a),a1*sin(a),r.uniform(-.051,.045)))
      r0=r.uniform(.025,.039)
      tube(B,[p+Vector((0,0,r0*t)) for t in (-.93,-.48,.31,.82,.99)],[r0*k for k in (.15,.79,1,.54,.08)],6,7,7)
  make(f'Rowan {j+1:02d} | rooted bole and sprays',*W)
  make(f'Rowan {j+1:02d} | scalloped pennate leaflets',*F)
  make(f'Rowan {j+1:02d} | clustered crimson fruit',*B)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==15,len(obs)
 t=bvh(obs,R);bear=0;gap=0
 for ob in obs:
  bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>1e-6,ob.name;bm.free()
  for v in ob.data.vertices:
   x,y,z=v.co;assert -155.0<x<-132.40 and -8.00<y<-.8 and 23.92<z<32.3,(ob.name,x,y,z)
 for x,y,h in X:
  z=top(x,y)
  for a in range(13):
   A=a*2*pi/13
   q=t((x+.06*cos(A),y+.06*sin(A),z-.36),(0,0,1),.40)
   assert q and q[0][2]<z-.05,(x,y,q);bear+=1
 for i in range(94):
  x=-155.06+i*.248
  for y in (-.77,-.55,.20,1,2,3,5,7,9):
   assert not t((x,y,34.9),(0,0,-1),12.5);gap+=1
 return dict(stage='S478',rowans=5,closed_wood_leaf_fruit_meshes=len(obs),seated_root_probes=bear,clear_existing_fern_and_boulder_gap_probes=gap,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S478 Rowan glade']='Five autumn rowans root on the old headland south of the S403 erratics, with russet pinnate leaves and crimson fruit. The original stones, ferns, and north opening remain intact.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
