import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S540 | '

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
# Cabinet is built from local u (front width), v (depth), h (height).
X,Y,Z=34.263,56.12,45.8
ROT=pi/2
def T(u,v,h):
 return (X+u*cos(ROT)-v*sin(ROT),Y+u*sin(ROT)+v*cos(ROT),Z+h)
C=None; M=[]
def make_mat(n,c,r):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
 return m
def obj(n,V,F,k):
 d=bpy.data.meshes.new(P+n);d.from_pydata([T(*a) for a in V],[],F);d.materials.append(M[k]);d.update()
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 o=bpy.data.objects.new(P+n,d);C.objects.link(o)
def box(n,a,b,c,d,e,f,k,ch=.007):
 assert min(b-a,d-c,f-e)>2*ch,(n,a,b,c,d,e,f,ch)
 V=[]
 for h,r in ((e,ch),(e+ch,0),(f-ch,0),(f,ch)):
  V.extend(((a+r,c+r,h),(b-r,c+r,h),(b-r,d-r,h),(a+r,d-r,h)))
 F=[(3,2,1,0)]+[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for i in (0,4,8) for j in range(4)]+[(12,13,14,15)]
 obj(n,V,F,k)
def lathe(n,x,y,profile,k):
 N=24;V=[(x+r*cos(2*pi*j/N),y+r*sin(2*pi*j/N),z) for z,r in profile for j in range(N)]
 F=[tuple(reversed(range(N)))]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(profile)-1) for j in range(N)]+[tuple(range(len(V)-N,len(V)))]
 obj(n,V,F,k)
def build():
 global C,M
 C=bpy.data.collections.new(P+'Watch changeover cupboard and hourglass');S.collection.children.link(C)
 M=[make_mat(*a) for a in [
  ('Oiled honey oak',(.441,.271,.139),.75),('Dark oak end grain',(.246,.143,.084),.83),
  ('Patinated sea-green paint',(.131,.271,.216),.67),('Bronze fittings',(.522,.329,.128),.46),
  ('Buff paper',(.774,.689,.486),.91),('Russet hide',(.344,.105,.062),.8),
  ('Green glass with sand',(.348,.587,.498),.28),('Dry flax',(.605,.527,.363),.85),
  ('Dark iron pin',(.18,.176,.157),.6)]]
 # Two visibly grounded plinth feet, restrained cap and airy divided shelf.
 for i,x in enumerate((-.53,.42)):
  box(f'Load bearing oak foot {i+1}',x,x+.11,.016,.373,-.014,.122,1)
 for i,x in enumerate((-.56,.491)):
  box(f'Green side cheek {i+1}',x,x+.069,0,.402,.113,1.125,2)
 box('Beveled continuous oak cap',-.584,.584,-.041,.431,1.12,1.186,0,.018)
 for i,z in enumerate((.126,.524)):
  box(f'Oak service shelf {i+1}',-.499,.499,-.003,.393,z,z+.062,0)
 box('Back boarding',-.505,.505,.358,.415,.183,1.122,1)
 box('Green upper cubby septum',-.029,.029,.038,.359,.58,1.128,2)
 # A low, faceted drawer and face trim. Static joinery, no animated furniture.
 box('Recessed lower drawer front',-.487,.487,-.029,.041,.226,.503,2)
 for i,(a,b,e,f) in enumerate(((-.465,.465,.450,.466),(-.465,.465,.263,.279),(-.465,-.449,.28,.449),(.449,.465,.28,.449))):
  box(f'Thin oak drawer beading {i+1}',a,b,-.043,-.028,e,f,0,.003)
 box('Bronze label plaque',-.078,.078,-.048,-.034,.350,.406,3,.004)
 for i,x in enumerate((-.047,.047)):
  box(f'Bronze grip seated boss {i+1}',x-.013,x+.013,-.081,-.046,.353,.381,3,.003)
 box('Bronze drawer pull',-.061,.061,-.088,-.067,.351,.383,3,.005)
 # A small set of stitched duty folios, one laid flat in the left cubby.
 for j,(z,w,k) in enumerate(((.584,.303,5),(.649,.27,2),(.708,.231,1))):
  l=-.42+j*.013
  box(f'Folio {j+1} lower cover',l,l+w,.079,.312,z,z+.013,k,.003)
  box(f'Folio {j+1} exposed leaf block',l+.010,l+w-.010,.087,.304,z+.011,z+.047,4,.004)
  box(f'Folio {j+1} upper cover',l,l+w,.079,.312,z+.045,z+.060,k,.003)
  box(f'Folio {j+1} stitched spine',l,l+w,.066,.093,z,z+.060,k,.004)
 for j in range(3):
  box(f'Folded flax duty towel {j+1}',.100-.006*j,.426+.006*j,.077+j*.012,.300,.583+.055*j,.641+.055*j,7,.011)
  box(f'Blue-green woven towel selvedge {j+1}',.110,.413,.073+j*.012,.088+j*.012,.595+.055*j,.617+.055*j,2,.003)
 # Turned base and cap of the crew changeover hourglass.
 for i,z in enumerate((1.185,1.499)):
  lathe(f'Hourglass turned retaining crown {i+1}',.293,.184,[(z,.111),(z+.012,.118),(z+.028,.105),(z+.042,.088)],0)
 for j in range(3):
  t=j*2*pi/3+.2;x=.293+.094*cos(t);y=.184+.094*sin(t)
  lathe(f'Hourglass bronze upright {j+1}',x,y,[(1.204,.015),(1.218,.013),(1.479,.013),(1.512,.015)],3)
 lathe('Hourglass bottle silhouette',.293,.184,[(1.225,.065),(1.254,.069),(1.294,.052),(1.328,.022),(1.347,.011),(1.365,.020),(1.413,.051),(1.462,.064),(1.505,.054)],6)
 # A separate handoff slip on top, weighted by a little seal stamp.
 box('Ledger slip unrolled top',-.408,-.100,.066,.295,1.185,1.197,4,.003)
 for j,w in enumerate((.168,.139,.184,.104)):
  box(f'Ink line {j+1}',-.366,-.366+w,.108+j*.036,.112+j*.036,1.196,1.199,1,.0005)
 lathe('Dark stamping seal on slip',-.154,.249,[(1.196,.027),(1.213,.029),(1.227,.016),(1.258,.019),(1.266,.014)],8)
R=((33.69,40.01),(54.0,60.0),(45.75,48.65))
old=[o for o in S.objects if not o.name.startswith(P)]
def tri(o):
 d=o.data;d.calc_loop_triangles()
 return BVHTree.FromPolygons([v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 obs=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name)
 assert len(obs)==48,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-8 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 E=bvh(old,R);N=bvh(obs,R)
 feet=0;wall=0;empty=0;route=0;front=0
 for uu in (-.507,-.476,-.448,.442,.475,.505):
  for vv in (.044,.13,.25,.33):
   p=T(uu,vv,.18)
   q=E(p,(0,0,-1),.23)
   assert q and q[1]=='S91 | watch floor' and abs(q[0][2]-Z)<.00005,(uu,vv,q)
   q=N(T(uu,vv,-.023),(0,0,1),.025)
   assert q and 'bearing oak foot' in q[1],(uu,vv,q);feet+=1
 for u in (-.51,-.30,0,.32,.51):
  for h in (.18,.39,.59,.86,1.13):
   q=E(T(u,.429,h),(-1,0,0),.08)
   assert q and q[1]=='S91 | relief partition south' and .024<(X-.429)-q[0][0]<.048,(u,h,q)
   wall+=1
 for i in range(15):
  for j in range(8):
   q=E(T(-.57+.081*i,-.06+.07*j,1.60),(0,0,-1),1.572)
   if j<=6:
    assert not q,(i,j,q);empty+=1
 for i in range(14):
  y=55.48+.141*i
  for z in (45.94,46.28,46.64,47.1,47.65):
   assert not N((35.36,y,z),(-1,0,0),1.000),(y,z)
   assert not E((35.36,y,z),(-1,0,0),1.000),(y,z)
   route+=1
 for i in range(19):
  x=34.16+.306*i
  for y in (58.28,58.57,58.84):
   assert not N((x,y,45.86),(0,0,1),2.36),(x,y)
   front+=1
 # Affirm the tools and linen sit on their supports, rather than just sharing a frame.
 by=lambda n:next(o for o in obs if n in o.name)
 assert tri(by('Folio 1 lower cover')).overlap(tri(by('service shelf 2')))
 assert tri(by('Folded flax duty towel 1')).overlap(tri(by('service shelf 2')))
 assert tri(by('retaining crown 1')).overlap(tri(by('continuous oak cap')))
 assert tri(by('Ledger slip')).overlap(tri(by('continuous oak cap')))
 return dict(stage='S540',closed_mesh_parts=len(obs),seated_contacts=4,sampled_floor_contacts=feet,back_wall_probes=wall,legacy_clearance_probes=empty,desk_route_probes=route,entry_route_probes=front,min_sampled_free_strip_m=1.000,old_mesh_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==h
if not verify:
 S['S540 North tower changeover cupboard']='Low oak cupboard along the relief-room partition for the watch crew beside the duty table; separate shelves hold stitched watch folios and folded flax. The hourglass and handoff slip are static props.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
