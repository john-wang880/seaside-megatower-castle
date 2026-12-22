import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S545 | '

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
R=((-59.6,-56.3),(-66.75,-64.37),(13.5,15.7))
WALL=[o for o in S.objects if o.name.startswith('S111 | continuous south wind baffle')]
def build():
 global C,M
 C=bpy.data.collections.new(P+'Harvest shelter | outside basket resting ledge');S.collection.children.link(C)
 for n,c,r,mx in [('Honey chestnut edge',(.439,.288,.151),.81,0),('Weathered chestnut slat',(.362,.260,.151),.87,0),('Light rubbed chestnut',(.519,.381,.216),.78,0),('Graphite forged iron',(.120,.137,.139),.64,.39),('Peened muted brass',(.56,.382,.190),.52,.56),('Pale shell maker inset',(.64,.64,.498),.73,.04)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=mx;M.append(m)
 for i,x in enumerate((-58.153,-57.089),1):
  box(f'Wall plate {i}',x-.042,x+.042,-64.556,-64.500,14.54,14.962,3)
  curve(f'Scrolled iron knee {i}',[(x,-64.536,14.595),(x,-64.613,14.604),(x,-64.695,14.655),(x,-64.769,14.751),(x,-64.841,14.843),(x,-64.944,14.898),(x,-65.043,14.921)],lambda j:(.023,.024,.026,.027,.026,.027,.022)[j],3,12,.92)
  box(f'Long bearing shoe {i}',x-.03,x+.03,-65.054,-64.538,14.903,14.953,3)
  for j,z in enumerate((14.565,14.948),1):
   curve(f'Peened cap {i}.{j}',[(x,-64.545,z),(x,-64.562,z),(x,-64.567,z)],lambda k:(.016,.015,.011)[k],4,12)
 for i in range(5):
  y=-65.071+i*.103
  box(f'Rain-spaced plank {i+1}',-58.315+.026*(i%2),-56.905-.024*(i%2),y,y+.090,14.943,15.008,(0,1,2,1,0)[i],.009)
 for i,x in enumerate((-58.223,-57.019),1):
  box(f'Underslat chestnut tie {i}',x-.038,x+.038,-65.065,-64.561,14.902,14.956,1,.006)
 box('Raised outer check lip',-58.304,-56.915,-65.081,-65.028,14.982,15.076,2,.012)
 for i,x in enumerate((-58.300,-56.925),1):
  box(f'Rounded end kerb {i}',x-.018,x+.022,-65.041,-64.584,14.979,15.058,0,.009)
 for i,x in enumerate((-58.154,-57.088),1):
  for j in range(5):
   y=-65.025+j*.103
   spin(f'Flush brass plank peg {i}.{j+1}',x,y,[(15.002,.0095),(15.010,.0095),(15.012,.006)],4,16)
 for i in range(3):
  x=-57.62+(i-1)*.045
  curve(f'Ivory lozenge inlay {i+1}',[(x,-65.0799,15.027),(x,-65.085,15.030),(x,-65.086,15.030)],lambda j:(.011,.010,.006)[j],5,4)
def tri(o):
 d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if o.modifiers else o.data;d.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 ns=[o for o in S.objects if o.name.startswith(P)]
 assert len(ns)==33,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-10 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 find=lambda n:next(o for o in ns if o.name==P+n)
 tr={o.name[len(P):]:tri(o) for o in ns}
 joins=0
 for i in (1,2):
  plate=tr[f'Wall plate {i}'];knee=tr[f'Scrolled iron knee {i}'];shoe=tr[f'Long bearing shoe {i}']
  assert any(plate.overlap(tri(o)) for o in WALL)
  assert plate.overlap(knee) and knee.overlap(shoe) and shoe.overlap(plate)
  joins+=4
  for j in range(1,6):
   plank=tr[f'Rain-spaced plank {j}']
   assert plank.overlap(shoe)
   assert plank.overlap(tr[f'Flush brass plank peg {i}.{j}'])
   joins+=2
 old=bvh([o for o in S.objects if o not in ns and o not in WALL],R)
 N=bvh(ns,R);clear=0
 for y in (-66.37,-66.24,-66.11,-65.98,-65.85,-65.72,-65.59,-65.46,-65.33,-65.21):
  for z in (14.07,14.15,14.3,14.45,14.6,14.75,14.9,15.05,15.2,15.35,15.5,15.65):
   assert not N((-59.4,y,z),(1,0,0),2.9),(y,z);clear+=1
 for x in (-58.26,-58.02,-57.81,-57.58,-57.38,-57.13,-57.0):
  for y in (-65.07,-64.97,-64.83,-64.71,-64.57):
   assert not old((x,y,15.12),(0,0,-1),.6),(x,y)
 water=0
 for i in range(4):
  y=-65.071+.096+i*.103
  for x in (-58.02,-57.8,-57.6,-57.4,-57.2):
   assert not N((x,y,15.02),(0,0,-1),.095),(x,y)
   water+=1
 return dict(stage='S545',closed_parts=len(ns),verified_wall_and_bearing_joints=joins,undisturbed_walk_rays=clear,draining_air_gaps=water,retained_scene_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['retained_scene_digest']==h
if not verify:
 S['S545 Harvest shelter basket ledge']='Shallow drip-spaced chestnut unloading shelf on outer south wind baffle; existing stone access slope and gate sweep untouched.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
