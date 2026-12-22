import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S547 | '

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
R=((3.88,6.14),(66.59,69.755),(32.59,34.50))
X=5.61;Y=69.38
def build():
 global C,M
 C=bpy.data.collections.new(P+'North sea arcade | drinking water set');S.collection.children.link(C)
 for n,c,r,metal in [('Dressed shell limestone',(.494,.473,.378),.86,0),('Beveled shellstone',(.642,.602,.484),.74,0),('Amber glazed earthenware',(.568,.302,.128),.35,.02),('Deep amber interior',(.308,.155,.064),.44,.02),('Faded cream slip',(.78,.671,.438),.45,0),('Sea-blue cup glaze',(.123,.331,.362),.38,.01),('Limestone salt tint',(.263,.326,.315),.79,0),('Cork dark honey',(.354,.226,.102),.89,0)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;M.append(m)
 spin('Socketed octagonal floor plinth',X,Y,[(32.616,.208),(32.637,.227),(32.678,.227),(32.698,.187),(32.708,.175)],[0,0,0,1,1],8)
 spin('Waisted octagonal pedestal',X,Y,[(32.689,.151),(32.721,.158),(32.759,.133),(32.852,.110),(33.059,.105),(33.204,.135),(33.244,.169),(33.273,.171)],[0,1,0,6,0,0,1,1],8)
 spin('Rounded circular dish slab',X,Y,[(33.257,.177),(33.272,.228),(33.311,.282),(33.334,.294),(33.369,.292),(33.379,.278)],[0,0,1,0,0,1],48)
 spin('Shallow dish edge rib',X,Y,[(33.326,.289),(33.329,.299),(33.341,.300),(33.347,.290),(33.346,.278),(33.329,.280)],6,48,True)
 x=X+.075;y=Y+.058
 spin('Turned pitcher with hollow neck',x,y,[(33.368,.075),(33.389,.093),(33.419,.093),(33.432,.100),(33.493,.131),(33.552,.128),(33.615,.102),(33.643,.071),(33.696,.054),(33.714,.064),(33.727,.064),(33.729,.044),(33.691,.041),(33.640,.055),(33.600,.087),(33.550,.110),(33.499,.114),(33.456,.092),(33.418,.072),(33.408,.016)],[2,2,4,2,2,2,2,2,2,4,4,3,3,3,3,3,3,3,3,3],64)
 # Pitcher handle curves from shoulder to belt on the north side.
 curve('Applied earthenware pitcher handle',[(x,y+.080,33.633),(x,y+.121,33.657),(x,y+.165,33.645),(x,y+.188,33.607),(x,y+.184,33.563),(x,y+.158,33.522),(x,y+.123,33.504)],lambda j:(.018,.022,.024,.023,.021,.018,.016)[j],2,16,1.08)
 for i,(z,r) in enumerate(((33.445,.108),(33.573,.121),(33.590,.115))):
  spin(f'Wiped pale slip line {i+1}',x,y,[(z-.004,r-.002),(z-.003,r+.001),(z+.002,r+.001),(z+.004,r-.003),(z+.002,r-.005),(z-.004,r-.004)],4,60,True)
 spin('Removable tapered cork',x,y,[(33.703,.040),(33.721,.044),(33.755,.051),(33.770,.041),(33.774,.025)],7,36)
 for i,(dx,dy) in enumerate(((-.153,-.024),(.021,-.166)),1):
  x=X+dx;y=Y+dy
  spin(f'Open glazed cup {i}',x,y,[(33.374,.040),(33.384,.048),(33.406,.048),(33.437,.057),(33.476,.064),(33.483,.065),(33.490,.061),(33.490,.050),(33.471,.051),(33.438,.046),(33.411,.039),(33.396,.034),(33.394,.015)],[5,5,5,5,5,4,4,5,5,5,5,5,5],40)
  spin(f'Cup foot glaze ring {i}',x,y,[(33.374,.045),(33.381,.052),(33.390,.052),(33.395,.047),(33.391,.040),(33.380,.040)],4,40,True)
 for i in range(6):
  a=i*pi/3; q=.011
  box(f'Dish pale stone pin {i+1}',X+.257*cos(a)-q,X+.257*cos(a)+q,Y+.257*sin(a)-q,Y+.257*sin(a)+q,33.374,33.384,1,.003)
def tri(o):
 d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if o.modifiers else o.data;d.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 ns=[o for o in S.objects if o.name.startswith(P)]
 assert len(ns)==20,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-10 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 m={o.name[len(P):]:o for o in ns}
 t={n:tri(o) for n,o in m.items()}
 joins=[('Socketed octagonal floor plinth','Waisted octagonal pedestal'),('Waisted octagonal pedestal','Rounded circular dish slab'),('Rounded circular dish slab','Turned pitcher with hollow neck'),('Turned pitcher with hollow neck','Applied earthenware pitcher handle')]
 joins += [('Rounded circular dish slab',f'Open glazed cup {i}') for i in (1,2)]
 for a,b in joins:assert t[a].overlap(t[b]),(a,b)
 old=[o for o in S.objects if o not in ns];E=bvh(old,R);N=bvh(ns,R)
 for a in range(12):
  x=X+.15*cos(a*pi/6);y=Y+.15*sin(a*pi/6)
  h=E((x,y,34.13),(0,0,-1),1.6)
  assert h and h[1].startswith('S90 |') and abs(h[0][2]-32.625)<.00001
  assert N((x,y,32.614),(0,0,1),.011),(x,y)
 clear=0
 for i in range(32):
  y=66.79+i*.071
  for j in range(22):
   z=32.651+j*.078
   assert not N((3.93,y,z),(1,0,0),2.19),(y,z);clear+=1
 cup=0
 for i,(dx,dy) in enumerate(((-.153,-.024),(.021,-.166)),1):
  B=bvh([m[f'Open glazed cup {i}']],R)
  for da in range(8):
   a=da*pi/4
   for r in (.0,.016,.027):
    h=B((X+dx+r*cos(a),Y+dy+r*sin(a),33.512),(0,0,-1),.14)
    assert h and h[0][2]<33.427,h;cup+=1
 for i in range(15):
  x=5.33+i*.039
  for j in range(12):
   y=69.085+j*.052
   h=E((x,y,33.85),(0,0,-1),1.2)
   assert not h,(x,y,h)
 return dict(stage='S547',closed_parts=len(ns),verified_fixture_joints=len(joins),floor_seat_samples=12,unaffected_arcade_walk_samples=clear,open_cup_interior_samples=cup,legacy_exclusion_probes=180,retained_scene_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['retained_scene_digest']==h
if not verify:
 S['S547 North sea arcade drinking set']='A refillable pitchered water setting behind the sheltered two-place bench, with a shellstone pedestal and separate hollow glazed cups; no legacy object changed.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
