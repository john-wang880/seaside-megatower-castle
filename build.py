import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S549 | '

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
R=((35.0,39.1),(58.55,60.53),(45.95,48.63))
X=37.148
def plaque(n,x,z,sx,sz,a,b,k,phase=0):
 Q=[(x+sx*cos(2*pi*i/40+phase),z+sz*sin(2*pi*i/40+phase)) for i in range(40)]
 return face(n,Q,a,b,k)
def face(n,Q,a,b,k):
 N=len(Q);V=[(x,y,z) for y in (a,b) for x,z in Q];F=[tuple(range(N)),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
 return mesh(n,V,F,[k]*len(F))
def build():
 global C,M
 C=bpy.data.collections.new(P+'Tower watch room | four-watch peg board');S.collection.children.link(C)
 for n,c,r,mx in [('Smoked oak',(.289,.190,.109),.84,0),('Polished chestnut bevel',(.459,.301,.151),.73,0),('Dulled brass',(.562,.377,.179),.44,.54),('Slate-blue inset',(.134,.262,.305),.81,.04),('Pale shell slip',(.761,.693,.508),.64,0),('Indigo linen',(.156,.232,.362),.96,0),('Dried red leather',(.374,.176,.124),.82,0),('Low green enamel',(.235,.406,.340),.52,.10)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=mx;M.append(m)
 ps=[(X-.290,46.995),(X+.290,46.995),(X+.300,47.045),(X+.300,47.519),(X+.228,47.585),(X+.136,47.623),(X,47.679),(X-.136,47.623),(X-.228,47.585),(X-.300,47.519),(X-.300,47.045)]
 face('Oak ogee board keyed against masonry',ps,60.358,60.441,0)
 ps2=[(X+(x-X)*.963,47.32+(z-47.32)*.952) for x,z in ps]
 face('Raised chestnut lip field',ps2,60.342,60.366,1)
 inn=[(X+(x-X)*.875,47.323+(z-47.32)*.869) for x,z in ps]
 face('Recessed slate-blue center',inn,60.327,60.351,3)
 for i,x in enumerate((X-.245,X+.245)):
  for j,z in enumerate((47.052,47.52)):
   plaque(f'Brass screw crown {i}.{j}',x,z,.013,.013,60.320,60.350,2)
 for j,z in enumerate((47.099,47.314),1):
  for i,x in enumerate((X-.121,X+.121),1):
   name=f'{j}.{i}'
   plaque(f'Watch station brass rim {name}',x,z+.076,.069,.048,60.314,60.337,2)
   plaque(f'Watch station shell inset {name}',x,z+.076,.062,.041,60.308,60.321,4)
   x0=x;h=z+.076
   loc={ (1,1):[(-.038,-.012),(-.031,-.005),(-.020,-.005),(-.004,.021),(.015,.013),(.019,-.005),(.035,-.005),(.041,-.012)],
       (1,2):[(-.043,-.014),(.045,-.014),(.045,-.004),(.016,-.004),(.012,.017),(-.013,.019),(-.022,-.005),(-.043,-.005)],
       (2,1):[(-.044,-.007),(-.020,-.007),(-.018,.009),(-.001,.022),(.024,.011),(.026,-.007),(.042,-.007),(.042,-.013),(-.044,-.013)],
       (2,2):[(-.037,.015),(-.017,.003),(.000,-.006),(.018,.004),(.038,.016),(.023,-.011),(-.006,-.018),(-.027,-.005)]}[(j,i)]
   face(f'Inlaid watch phase {name}',[(x0+u,h+v) for u,v in loc],60.301,60.316,7 if j==2 else 3)
   curve(f'Short brass watch peg {name}',[(x,60.338,z),(x,60.302,z),(x,60.271,z+.011),(x,60.253,z+.018)],lambda m:(.014,.015,.012,.010)[m],2,12)
 # One marker is hung from the last station. The other slots stand visibly free.
 x=X+.121;z=47.314
 curve('Blue linen loop on duty marker',[(x-.011,60.279,z-.084),(x-.022,60.275,z-.019),(x,60.271,z+.015),(x+.022,60.269,z-.019),(x+.009,60.276,z-.084)],.0045,5,8)
 face('Russet current-watch tally card',[(x-.033,z-.071),(x+.033,z-.071),(x+.033,z-.149),(x+.021,z-.163),(x-.021,z-.163),(x-.033,z-.149)],60.261,60.281,6)
 plaque('Ivory tally lozenge',x,z-.123,.015,.022,60.255,60.267,4)
 # Thin contrasting navette echoes the neighboring window head without covering the aperture.
 face('Upper inlaid tidal eye',[(X-.108,47.548),(X-.058,47.524),(X,47.510),(X+.058,47.524),(X+.108,47.548),(X+.053,47.567),(X,47.579),(X-.053,47.567)],60.313,60.331,2)
 plaque('Upper enamel pupil',X,47.548,.039,.021,60.307,60.318,7)
def tri(o):
 d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if o.modifiers else o.data;d.calc_loop_triangles()
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 ns=[o for o in S.objects if o.name.startswith(P)]
 assert len(ns)==28,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-10 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 tt={o.name[len(P):]:tri(o) for o in ns}
 w=bpy.data.objects['S91 | north pier lining.002'];wall=tri(w)
 a=tt['Oak ogee board keyed against masonry'];b=tt['Raised chestnut lip field'];c=tt['Recessed slate-blue center']
 assert a.overlap(wall) and a.overlap(b) and b.overlap(c)
 for j in (1,2):
  for i in (1,2):
   s=f'{j}.{i}';r=tt[f'Watch station brass rim {s}'];sh=tt[f'Watch station shell inset {s}'];ph=tt[f'Inlaid watch phase {s}']
   assert c.overlap(r) and r.overlap(sh) and sh.overlap(ph),(s,'face')
   assert c.overlap(tt[f'Short brass watch peg {s}']),(s,'peg')
 assert tt['Russet current-watch tally card'].overlap(tt['Blue linen loop on duty marker'])
 old=[o for o in S.objects if o not in ns and o!=w]
 E=bvh(old,R);N=bvh(ns,R)
 for i in range(15):
  x=36.856+i*.041
  for j in range(21):
   z=47.004+j*.031
   h=E((x,60.221,z),(0,1,0),.210)
   assert not h,(x,z,h)
 p=0
 for base in (35.16,37.61):
  for i in range(15):
   for j in range(28):
    x=base+i*.091;z=46.30+j*.086
    assert not N((x,59.60,z),(0,1,0),.91),(x,z)
    p+=1
 return dict(stage='S549',closed_parts=len(ns),pier_and_layer_contacts=3,watch_station_mounts=16,retained_window_bay_samples=p,old_feature_exclusion_samples=315,retained_scene_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['retained_scene_digest']==h
if not verify:
 S['S549 Watch room four-watch board']='A brass-and-shell peg board keying watch tokens on the pier between the original window benches; one tally is shown hung.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
