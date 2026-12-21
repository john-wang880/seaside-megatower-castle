import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S542 | '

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
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
OLD=[o for o in S.objects if not o.name.startswith(P)]
R=((16.30,17.30),(45.97,47.04),(29.794,30.28))
E=bvh(OLD,R)
C=None;M=[]
def T(u,v,h):return (17.259-v,46.536+u,29.8+h)
def put(n,V,F,k):
 d=bpy.data.meshes.new(P+n);d.from_pydata([T(*v) for v in V],[],F);d.materials.append(M[k]);d.update()
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 o=bpy.data.objects.new(P+n,d);C.objects.link(o);return o
def loft(n,rows,k):
 N=len(rows[0]);L=len(rows)
 F=[tuple(reversed(range(N)))]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(L-1) for j in range(N)]+[tuple(range((L-1)*N,L*N))]
 return put(n,[a for row in rows for a in row],F,k)
def box(n,a,b,c,d,e,f,k,r=.002,tr=None):
 rows=[[(a+q,c+q,z),(b-q,c+q,z),(b-q,d-q,z),(a+q,d-q,z)] for z,q in ((e,r),(e+r,0),(f-r,0),(f,r))]
 if tr:rows=[[tr(*p) for p in row] for row in rows]
 return loft(n,rows,k)
def lathe(n,u,v,profile,k,N=26):
 return loft(n,[[(u+r*cos(i*2*pi/N),v+r*sin(i*2*pi/N),z) for i in range(N)] for z,r in profile],k)
def rod(n,a,b,profile,k):
 a,b=Vector(a),Vector(b);D=(b-a).normalized();Q=D.cross(Vector((0,0,1))).normalized()
 if Q.length<1e-6:Q=Vector((1,0,0))
 Rr=Q.cross(D).normalized()
 return loft(n,[[tuple(a+(b-a)*t+r*(Q*cos(i*2*pi/12)+Rr*sin(i*2*pi/12))) for i in range(12)] for t,r in profile],k)
def lid(u,v,h):
 # Local lid thickness t, height along the open lid q. Backward slope away from the reader.
 return (u,.220+.145*h+v,.077+h-.145*v)
def build():
 global C,M
 C=bpy.data.collections.new(P+'Family reading table | tide-chart pigment chest');S.collection.children.link(C)
 for n,c,r in [('Tidewood walnut',(.300,.171,.091),.83),('Ochre oak edge',(.476,.338,.180),.77),('Deep petrol felt',(.127,.233,.220),.92),('Cast gilt brass',(.510,.364,.144),.52),('Ivory tin glaze',(.726,.688,.551),.55),('Verdigris wash',(.208,.424,.335),.82),('Lapis meal',(.149,.295,.495),.87),('Red ochre cake',(.487,.209,.122),.87),('Warm yellow earth',(.643,.480,.202),.91),('Carbon wash',(.158,.157,.147),.86),('Ink-blue glass',(.139,.261,.315),.41),('Deerskin brush rest',(.421,.240,.164),.89),('Bundled dark hair',(.184,.123,.081),.93)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;M.append(m)
 # Thin pegs seat the chest at the unoccupied reader's end of the existing oak table.
 for s,u in ((-1,-.238),(1,.236)):
  for j,v in enumerate((.019,.186)):
   box(f'Bedded chest pad {s:+d}/{j+1}',u-.019,u+.019,v-.011,v+.015,-.002,.013,0)
 box('Walnut chest solid base',-.274,.274,.0,.221,.009,.033,0,.004)
 box('Deep felt tray liner',-.252,.252,.018,.201,.031,.037,2,.002)
 for s,u in ((-1,-.266),(1,.266)):
  box(f'Joined side cheek {s:+d}',u-.009,u+.009,.007,.218,.030,.077,1,.002)
 box('Joined front wall',-.271,.271,.002,.020,.031,.079,0,.003)
 box('Joined back wall',-.271,.271,.202,.222,.029,.083,0,.003)
 box('Ochre crest strip',-.246,.246,-.002,.004,.053,.069,1,.0015)
 box('Cast latch escutcheon',-.037,.037,-.007,.004,.044,.078,3,.002)
 box('Cast latch catch',-.014,.014,-.014,-.004,.054,.066,3,.001)
 for u in (-.176,.174):
  rod(f'Lid turned hinge {u:+.2f}',(u-.033,.221,.076),(u+.033,.221,.076),[(0,.009),(.07,.011),(.93,.011),(1,.009)],3)
  box(f'Bronze short hinge leaf {u:+.2f}',u-.024,u+.024,.204,.222,.068,.078,3,.002)
 box('Open lid framed tidewood board',-.274,.274,-.006,.018,.001,.201,0,.005,lid)
 box('Recessed green lid facing',-.249,.249,-.010,-.005,.022,.18,2,.0016,lid)
 for s,u in ((-1,-.26),(1,.26)):
  box(f'Ochre lid perimeter side {s:+d}',u-.008,u+.008,-.012,-.002,.009,.193,1,.002,lid)
 for s,h in ((-1,.012),(1,.190)):
  box(f'Ochre lid perimeter tie {s:+d}',-.253,.253,-.012,-.002,h-.005,h+.006,1,.0017,lid)
 # Tiny knocked-in brass strips form a tide motif on the inside of the lid.
 for j in range(3):
  for i in range(9):
   a=-.164+i*.040
   h=.054+.035*j+.006*sin(1.14*i+.63*j)
   box(f'Brass lid tide line {j+1}/{i+1}',a,a+.025,-.012,-.008,h,h+.0033,3,.0008,lid)
 for j,(u,k) in enumerate(((-.202,6),(-.116,5),(-.030,7),(.057,8),(.144,9))):
  v=.145
  # A true ceramic pan with an inward turn, with a shallow visible pigment cake.
  lathe(f'Tin glaze pigment well {j+1}',u,v,[(.036,.030),(.041,.034),(.069,.036),(.074,.033),(.074,.027),(.067,.026),(.044,.023)],4)
  lathe(f'Seated mineral pigment {j+1}',u,v,[(.043,.020),(.047,.024),(.058+.001*sin(j),.024),(.061+.002*cos(j),.021)],k)
 lathe('Ink phial shaped base and neck',.222,.145,[(.035,.021),(.040,.027),(.072,.028),(.088,.026),(.101,.012),(.115,.012),(.118,.014)],10)
 lathe('Ink phial cork stop',.222,.145,[(.116,.011),(.123,.014),(.134,.012)],1)
 box('Long deerskin double brush bed',-.237,.218,.036,.085,.035,.045,11)
 for j,(ua,ub,v) in enumerate(((-.207,.111,.050),(-.139,.202,.071))):
  a=(ua,v,.051);b=(ub,v+.007,.051)
  rod(f'Polished brush handle {j+1}',a,b,[(0,.0042),(.19,.0054),(.81,.006),(1,.0044)],1)
  tip=(ub+.035,v+.008,.051)
  rod(f'Bronze quill ferrule {j+1}',(ub-.030,v+.006,.051),(ub+.009,v+.007,.051),[(0,.006),(.95,.0061),(1,.0052)],3)
  rod(f'Hand cut brush hair {j+1}',(ub+.006,v+.007,.051),tip,[(0,.005),(.32,.0055),(.89,.0023),(1,.0008)],12)
def tri(o):
 d=o.data;d.calc_loop_triangles()
 return BVHTree.FromPolygons([v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 ns=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name)
 assert len(ns)==69,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>2e-10 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 N=bvh(ns,R);sc=0;pad=0;outside=0
 for j in range(15):
  u=-.28+j*.04
  for i in range(12):
   v=-.017+i*.025
   a=E(T(u,v,.29),(0,0,-1),.32)
   assert a and a[1]=='S89 | family reading table top' and abs(a[0][2]-29.8)<.00001,(u,v,a)
   sc+=1
 for u in (-.24,-.23,.23,.24):
  for v in (.018,.023,.182,.187):
   a=N(T(u,v,-.005),(0,0,1),.012)
   assert a and 'Bedded chest pad' in a[1] and -.004<a[0][2]-29.8<0,(u,v,a)
   pad+=1
 for i in range(12):
  x=16.37+i*.051
  for j in range(13):
   y=46.247+j*.047
   assert N((x,y,30.23),(0,0,-1),.447) is None,(x,y)
   outside+=1
 take=lambda n:next(o for o in ns if n in o.name)
 B=tri(take('felt tray liner'))
 for o in ns:
  if 'glaze pigment well' in o.name or 'shaped base and neck' in o.name:
   assert B.overlap(tri(o)),o.name
 O=tri(take('Open lid framed'))
 for o in ns:
  if 'Lid turned hinge' in o.name:
   assert O.overlap(tri(o)) and tri(take('Joined back wall')).overlap(tri(o)),o.name
 return dict(stage='S542',closed_parts=len(ns),contact_pads=pad,prior_tabletop_clearance_probes=sc,clear_chart_stand_probes=outside,pan_and_phial_seated_contacts=6,lid_hinge_joints=2,retained_scene_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['retained_scene_digest']==h
if not verify:
 S['S542 Family tide-chart painting box']='An open pigment case sits at the clear end of the family table, alongside the existing reading chart, tray and reflector. Five mineral colors, brushes and ink are fixed props.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
