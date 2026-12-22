import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S546 | '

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
C=None;M=[]
def mesh(n,V,F,K):
 d=bpy.data.meshes.new(P+n);d.from_pydata(V,[],F);d.update()
 for m in M:d.materials.append(m)
 for f,k in zip(d.polygons,K):f.material_index=k
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 o=bpy.data.objects.new(P+n,d);C.objects.link(o);return o
def loft(n,rows,k,wrap=False):
 N=len(rows[0]);L=len(rows)
 F=[];K=[]
 if not wrap:F.append(tuple(reversed(range(N))));K.append(k if isinstance(k,int) else k[0])
 for i in range(L if wrap else L-1):
  a=i*N;b=((i+1)%L)*N
  for j in range(N):
   j1=(j+1)%N;F.append((a+j,a+j1,b+j1,b+j));K.append(k if isinstance(k,int) else k[i%len(k)])
 if not wrap:F.append(tuple(range((L-1)*N,L*N)));K.append(k if isinstance(k,int) else k[-1])
 return mesh(n,[a for row in rows for a in row],F,K)
def box(n,a,b,c,d,e,f,k,h=.004):
 return loft(n,[[(a+r,c+r,z),(b-r,c+r,z),(b-r,d-r,z),(a+r,d-r,z)] for z,r in ((e,h),(e+h,0),(f-h,0),(f,h))],k)
def curve(n,path,thick,k,segs=12,w=1.0):
 rows=[]
 for j,p in enumerate(path):
  a=Vector(path[max(j-1,0)]);b=Vector(path[min(j+1,len(path)-1)])
  t=(b-a).normalized();u=t.cross(Vector((1,0,0))).normalized();v=u.cross(t).normalized();q=Vector(p)
  assert u.length>.8
  r=thick(j) if callable(thick) else thick
  rows.append([tuple(q+r*(u*cos(2*pi*i/segs)+v*w*sin(2*pi*i/segs))) for i in range(segs)])
 return loft(n,rows,k)
def spin(n,x,y,p,k,N=44,wrap=False):
 return loft(n,[[(x+r*cos(i*2*pi/N),y+r*sin(i*2*pi/N),z) for i in range(N)] for z,r in p],k,wrap)
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
R=((-143.1,-138.5),(55.7,62.8),(34.7,39.9))
old=[o for o in S.objects if not o.name.startswith(P)]
terrain=[o for o in old if o.name.startswith('V002 |')]
T=bvh(terrain,R)
O=bvh([o for o in old if o not in terrain],R)
X=-141.99; Y=56.93
def zground(x,y):
 h=T((x,y,39.8),(0,0,-1),5.1)
 assert h and h[1].startswith('V002 |'),(x,y,h)
 return h[0][2]
def face(n,coords,a,b,k):
 V=[(X+x,y,z) for y in (a,b) for x,z in coords]
 N=len(coords);F=[tuple(range(N)),tuple(reversed(range(N,2*N)))]+[(i,N+i,N+(i+1)%N,(i+1)%N) for i in range(N)]
 return mesh(n,V,F,[k]*len(F))
def rock(n,x,y,rx,ry,height,k):
 s=[(.94,-.32),(.99,.32),(.55,.86),(-.46,1),(-1,.34),(-.80,-.69),(.09,-.90)]
 z0=min(zground(x+a*rx,y+b*ry) for a,b in s)-.092
 z1=max(zground(x+a*rx,y+b*ry) for a,b in s)
 return loft(n,[[(x+a*rx*d+u,y+b*ry*d,z+(i%3-1)*.011) for i,(a,b) in enumerate(s)] for d,u,z in ((.84,0,z0),(1,0,z1+.026),(.78,.011,z1+height))],[k,k,k])
def build():
 global C,M
 C=bpy.data.collections.new(P+'Northwest forest stair | quarried waymark');S.collection.children.link(C)
 for n,c,r in [('Dark green slate',(.155,.208,.211),.78),('Tooled slate bevel',(.276,.318,.315),.79),('Split weathered slate',(.221,.264,.256),.86),('Ivory quartz stair',(.77,.725,.537),.62),('Quartz shading',(.562,.554,.445),.69),('Lichen pale celadon',(.362,.432,.297),.94),('Ochre edge',(.466,.422,.27),.87)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;M.append(m)
 rock('Deep dressed socket stone',X,Y,.294,.272,.255,2)
 rows=[]
 for z,w,v,u in [(36.135,.179,.120,0),(36.402,.233,.157,0),(36.490,.220,.151,.007),(37.242,.205,.146,.009),(37.372,.169,.096,-.016),(37.450,.073,.061,-.049)]:
  # A broad planar south face between chamfered arrises.
  rows.append([(X+u-w+.045,Y-v,z),(X+u+w-.044,Y-v,z),(X+u+w,Y-v+.032,z),(X+u+w-.011,Y+v-.016,z),(X+u+w-.061,Y+v,z),(X+u-w+.048,Y+v,z),(X+u-w,Y+v-.037,z),(X+u-w,Y-v+.042,z)])
 o=loft('Slate waymark with a chipped crest',rows,0)
 for p in o.data.polygons:
  if p.index in (1,2,8,9,16,17,24,25,32,33,len(o.data.polygons)-1):p.material_index=1
 # Inlaid rising stair and a diamond glint above, legible on the approach.
 face('Quartz stair glyph',[(-.137,36.732),(-.137,36.766),(-.067,36.766),(-.067,36.836),(.003,36.836),(.003,36.907),(.073,36.907),(.073,36.977),(.141,36.977),(.141,36.942),(.106,36.942),(.106,36.871),(.038,36.871),(.038,36.803),(-.033,36.803),(-.033,36.732)],56.769,56.794,3)
 face('Quartz diamond',[(.082,37.091),(.132,37.142),(.082,37.204),(.030,37.142)],56.773,56.797,3)
 face('Worn ochre line',[(-.101,36.670),(.106,36.679),(.121,36.667),(-.115,36.659)],56.773,56.795,6)
 for i,(x,y,a,b,h,k) in enumerate([(-142.206,56.620,.109,.140,.124,0),(-142.006,56.530,.094,.124,.105,2),(-141.803,56.595,.102,.102,.096,1),(-142.15,57.286,.125,.083,.13,2),(-141.842,57.255,.1,.098,.12,2),(-142.23,56.48,.049,.052,.053,1),(-141.708,56.645,.035,.047,.047,0)]):
  rock(f'Set packing chip {i+1}',x,y,a,b,h,k)
 for i,(x,z,rx,rz) in enumerate([(-.104,37.043,.023,.018),(-.116,37.086,.013,.013),(.138,36.583,.024,.017),(-.071,37.155,.014,.018)]):
  face(f'Lichen fleck {i+1}',[(x-rx,z),(x-.22*rx,z-rz),(x+rx,z-.22*rz),(x+.35*rx,z+rz),(x-.52*rx,z+.8*rz)],56.774,56.797,5)
def tri(o):
 d=o.data;d.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 ns=[o for o in S.objects if o.name.startswith(P)]
 assert len(ns)==16,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-9 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 m={o.name[len(P):]:o for o in ns}
 t=tri(m['Slate waymark with a chipped crest'])
 assert t.overlap(tri(m['Deep dressed socket stone']))
 for n,o in m.items():
  if n.startswith(('Quartz','Lichen','Worn')):assert t.overlap(tri(o)),n
  if n.startswith(('Set packing','Deep dressed')):
   c=sum((o.matrix_world@v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
   N=bvh([o],R);z=zground(c.x,c.y)
   a=N((c.x,c.y,z-.57),(0,0,1),.57)
   b=N((c.x,c.y,z+.75),(0,0,-1),.75)
   assert a and b,(n,a,b,z)
 N=bvh(ns,R);clear=0
 for i in range(43):
  y=55.8+i*.154
  for j in range(22):
   z=35.0+j*.216
   assert not N((-141.53,y,z),(1,0,0),3.0),(y,z)
   clear+=1
 for i in range(13):
  x=-142.265+i*.045
  for j in range(18):
   z=36.31+j*.073
   assert not O((x,56.64,z),(0,1,0),.5),(x,z)
 return dict(stage='S546',closed_parts=len(ns),verified_inlay_seats=7,terrain_embedded_supports_and_chips=8,unchanged_approach_clearance_samples=clear,old_feature_exclusion_samples=234,retained_scene_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['retained_scene_digest']==h
if not verify:
 S['S546 Northwest forest stair waymark']='Low hewn slate marker with an inset rising stair glyph and quartz glint, on the outside of the fitted apron, preserving the tread and rails.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
