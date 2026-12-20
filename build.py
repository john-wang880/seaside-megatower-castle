"""S510 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S510 | '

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
from math import cos,sin,pi
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-49,-34),(-122,-107.5),(0,9))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
O=bvh([o for o in old if not o.name.startswith('V002 | western headland') and not any(t in o.name for t in ('S104 | old meadow','ocean','Open sea','Broken coastal surf'))],R)
D=[(-44.55,-117.16,2.04,3.36,1.10,-.14),(-45.57,-111.04,2.24,2.37,.94,.17)]
def ground(x,y):
 h=G((x,y,9),(0,0,-1),8);assert h,(x,y)
 return h[0][2]
def dune(i,r,a):
 x,y,rx,ry,h,p=D[i]
 u=r*cos(a);v=r*sin(a)
 xx=x+rx*(u*(1+.11*sin(3*a+i)*r)+p*v+.15*v*v)
 yy=y+ry*(v+.09*u*v+.04*r*r*cos(4*a))
 g=ground(xx,yy)
 relief=h*max(0,1-r*r)**1.58*(.89-.20*u+.12*v+.08*sin(7*r+3*a)*r)
 return xx,yy,g+relief-.057*r**7,g
def add(a,v,f,m):
 l=len(a[0]);a[0].extend(v);a[1].extend(tuple(j+l for j in q) for q in f);a[2].extend([m]*len(f) if type(m)==int else m)
def mesh(name,a,col,ms):
 me=bpy.data.meshes.new(P+name);me.from_pydata(a[0],[],a[1]);me.update();assert not me.validate()
 for m in ms:me.materials.append(m)
 for p,ix in zip(me.polygons,a[2]):p.material_index=ix
 b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
 ob=bpy.data.objects.new(P+name,me);col.objects.link(ob)
def tufts():
 for i in range(2):
  rnd=Random(2420+i)
  for j in range((24,19)[i]):
   a=2*pi*j/.618034+rnd.uniform(-.35,.35)
   r=rnd.uniform(.13,.73)
   if cos(a)>.50:r*=.75
   x,y,_,_=dune(i,r,a)
   yield i,x,y,rnd
def build():
 col=bpy.data.collections.new(P+'East inlet foredune');S.collection.children.link(col)
 mats=[]
 for n,c in [('dry grey gold sand',(.491,.427,.292)),('windward pale drift',(.548,.485,.329)),('fine ochre ridge',(.469,.390,.257)),('dark lag rim',(.386,.355,.249)),('grey green marram',(.264,.342,.141)),('bleached marram',(.425,.421,.224)),('deep bent leaf',(.185,.261,.102))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);mats.append(m)
 for i in range(2):
  N=15;K=60
  V=[];F=[];M=[]
  for bot in (False,True):
   for j in range(N+1):
    for k in range(1 if j==0 else K):
     x,y,z,g=dune(i,j/N,2*pi*k/K);V.append((x,y,g-.30) if bot else (x,y,z))
  C=1+N*K
  def q(f,m):
   F.append(tuple(f));M.append(m)
  for l in range(K):
   n=(l+1)%K;q((0,1+l,1+n),0);q((C,1+n+C,1+l+C),3)
   for j in range(1,N):
    a=1+(j-1)*K+l;b=a-l+n;c=b+K;d=a+K
    ang=2*pi*(l+.5)/K
    w=(j+.77*sin(3*ang)+.30*sin(7*ang))/N
    m=3 if w>.929 else (1 if .47<w<.58 and cos(ang)>.18 else (2 if .72<w<.87 and cos(ang)<.43 else 0))
    q((a,d,c,b),m);q((b+C,c+C,d+C,a+C),3)
   a=1+(N-1)*K+l;b=a-l+n;q((a,b,b+C,a+C),3)
  mesh(('Seaward' if not i else 'Upper')+' asymmetric sand shoulder',[V,F,M],col,mats)
 bpy.context.view_layer.update()
 B=bvh([o for o in col.objects],R)
 for i in range(2):
  pack=[[],[],[]]
  for z0,x,y,rnd in tufts():
   if z0!=i:continue
   for j in range(rnd.randint(7,11)):
    a=2*pi*j/.618034+rnd.uniform(-.4,.4)
    X=x+rnd.uniform(-.125,.125);Y=y+rnd.uniform(-.125,.125)
    q=B((X,Y,8),(0,0,-1),7);assert q
    Z=q[0][2]-.028
    l=rnd.uniform(.23,.66);d=rnd.uniform(.11,.34);w=rnd.uniform(.009,.021)
    vs=[]
    for t in (0,.22,.51,.77,1):
     c=Vector((X+d*(.67*cos(a)*t+.55*t*t),Y+d*sin(a)*t,Z+l*(1.55*t-.68*t*t)))
     p=Vector((-sin(a),cos(a),0))*w*(1-.90*t);b=Vector((0,0,.004*(1-.82*t)))
     vs.extend((c-p-b,c+p-b,c+p+b,c-p+b))
    fs=[(3,2,1,0),(16,17,18,19)]
    for k in range(4):
     for n in range(4):
      u=4*k+n;v=4*k+(n+1)%4;fs.append((u,v,v+4,u+4))
    add(pack,vs,fs,4+(j%3))
  mesh(('Seaward' if not i else 'Upper')+' wind-laid marram colony',pack,col,mats)
def qa():
 objs=[o for o in S.objects if o.name.startswith(P)];assert len(objs)==4
 for o in objs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>0,o.name;b.free()
  assert all(-48.85<v.co.x<-42.05 and -121<v.co.y<-108.18 and 2.<v.co.z<7.4 for v in o.data.vertices),o.name
 B=bvh([o for o in objs if 'sand shoulder' in o.name],R);T=bvh(objs,R)
 bearing=margin=crest=protected=roots=oldclear=0
 for i in range(2):
  for j in range(36):
   a=2*pi*(j+.26)/36
   for r in (.22,.45,.64,.79,.985):
    x,y,z,g=dune(i,r,a)
    q=B((x,y,8),(0,0,-1),7);assert q,(i,j,r,x,y)
    if r<.8 and q[0][2]>g+.065:bearing+=1
    if r>.98 and q[0][2]<g+.021:margin+=1
    h=O((x,y,8),(0,0,-1),7)
    assert not h or h[0][2]<g+.028,(i,j,r,h,g);oldclear+=1
    if r==.22 and q[0][2]>g+.54:crest+=1
 for i,x,y,_ in tufts():
  g=B((x,y,8),(0,0,-1),7);assert g and g[0][2]>ground(x,y)+.11;roots+=1
 for j in range(61):
  y=-120.82+j*.2
  for k in range(17):
   x=-41.83+.37*k
   assert not T((x,y,8),(0,0,-1),7);protected+=1
 assert bearing>250 and margin>=52 and crest>=66
 return dict(stage='S510',closed_batches=4,foredune_shoulders=2,marram_root_groups=roots,buried_margin_probes=margin,exposed_deposition_probes=bearing,crest_relief_probes=crest,old_feature_separation_probes=oldclear,protected_path_and_foreshore_probes=protected,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S510 East inlet foredune']='Two asymmetrical grounded sand shoulders with wind-laid marram on the landward side of the east inlet footpath. Old path, shingle and drainage gaps retained. Static scene.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
