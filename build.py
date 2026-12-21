import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S543 | '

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
from random import Random
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
OLD=[o for o in S.objects if not o.name.startswith(P)]
R=((-278,-270.7),(-99,-87.3),(1.2,13.0))
rock=[o for o in OLD if o.name.startswith('V002 | western headland')]
G=bvh(rock,R)
E=bvh([o for o in OLD if o not in rock and not o.name.startswith(('Open sea','Distant ocean','Broken coastal surf'))],R)
def ground(x,y):
 p=G((x,y,12.98),(0,0,-1),11.77)
 assert p,(x,y)
 return p[0][2]
C=None; M=[]
def mesh(n,V,F,K):
 d=bpy.data.meshes.new(P+n);d.from_pydata(V,[],F);d.update()
 for m in M:d.materials.append(m)
 for f,k in zip(d.polygons,K):f.material_index=k
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 o=bpy.data.objects.new(P+n,d);C.objects.link(o);return o
def shaft(n,PX,seed,bands=18):
 rng=Random(seed);L=len(PX);N=bands
 phi=[2*pi*j/N for j in range(N)]
 cof=[rng.uniform(.91,1.12) for j in range(N)]
 lengths=[rng.uniform(-.75,.75) for j in range(N)]
 rows=[];centers=[];axes=[]
 for i,(x,y,z,r) in enumerate(PX):
  a=Vector(PX[max(i-1,0)][:3]);b=Vector(PX[min(i+1,L-1)][:3]);t=(b-a).normalized()
  u=t.cross(Vector((0,0,1))).normalized();v=u.cross(t).normalized()
  assert u.length>.9
  p=Vector((x,y,z));centers.append(p);axes.append(t)
  row=[]
  for j,ang in enumerate(phi):
   ang+=.081*sin(.75*i)+.035*sin(.29*i+j)
   r2=r*cof[j]*(1+.052*sin(1.20*i+2.6*j))
   l=(r*.53*lengths[j] if i in (0,L-1) else .028*sin(.62*i+1.77*j))
   # Broken end fibres vary in length; the long faces remain split into grain bands.
   row.append(tuple(p+r2*(u*cos(ang)+.89*v*sin(ang))+l*t))
  rows.append(row)
 V=[p for row in rows for p in row];F=[];K=[]
 for i in range(L-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N
   F.append((a,b,b+N,a+N))
   k=(0,1,2,0,3,1,4,2,1,2,3,2,1,0,5,1,0,2)[j%18]
   if i in (0,L-2) and j%5==3:k=4
   K.append(k)
 for k in (0,L-1):
  p=centers[k];t=axes[k]*(1 if k==L-1 else -1)
  prev=[k*N+j for j in range(N)]
  for f,col in ((.82,3),(.74,2),(.61,6),(.50,4),(.37,2),(.23,6)):
   base=len(V)
   V.extend(tuple(p+f*(Vector(b)-p)+.014*sin(7.3*f)*t) for b in rows[k]);nxt=[base+j for j in range(N)]
   F.extend((prev[j],prev[(j+1)%N],nxt[(j+1)%N],nxt[j]) for j in range(N));K.extend((col,)*N);prev=nxt
  F.append(tuple(prev));K.append(3)
 return mesh(n,V,F,K)
def set_log(pos):
 return [(x,y,ground(x,y)+.61*r+a,r) for x,y,r,a in pos]
mainp=[(-275.22,-97.38,.40,.047),(-275.30,-96.91,.48,.020),(-275.22,-96.27,.46,.022),(-275.15,-95.56,.423,.037),(-275.09,-94.82,.386,.063),(-274.95,-94.17,.334,.044),(-274.65,-93.43,.300,.018),(-274.37,-92.80,.277,.044),(-274.29,-92.14,.235,.054),(-274.18,-91.57,.182,.065),(-274.03,-91.18,.134,.091)]
minor=[(-273.51,-93.91,.23,.022),(-273.51,-93.45,.25,.028),(-273.64,-92.87,.222,.031),(-273.77,-92.23,.201,.024),(-273.62,-91.62,.158,.046),(-273.50,-91.06,.136,.033),(-273.28,-90.51,.087,.066)]
small=[(-276.01,-96.80,.42,.14,.022),(-276.15,-95.79,.32,.144,.021),(-275.80,-94.68,.40,.106,.020),(-275.61,-93.22,.32,.098,.028),(-274.90,-92.03,.29,.105,.010),(-275.32,-91.12,.37,.112,.017),(-274.39,-89.70,.29,.108,.006),(-273.85,-89.33,.23,.082,.006),(-273.02,-92.87,.45,.094,.008),(-273.06,-94.58,.40,.100,.023),(-274.12,-95.84,.45,.089,.029),(-274.38,-96.92,.37,.112,.008)]
def build():
 global C,M
 C=bpy.data.collections.new(P+'West shore catch of silvered driftwood');S.collection.children.link(C)
 for n,c,r in [('Silver bark shard',(.459,.410,.347),.86),('Grey weathered wood',(.366,.321,.267),.91),('Sun-bleached grain',(.572,.503,.373),.89),('Damp root stain',(.285,.243,.196),.92),('Washed heartwood',(.631,.521,.340),.84),('Olive-black bark pockets',(.253,.259,.188),.94),('Light exposed silver fibre',(.696,.602,.456),.85),('Shale warming in the sun',(.382,.383,.335),.94),('Pale flat shell flecks',(.670,.638,.541),.92)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;M.append(m)
 roots=set_log(mainp)
 shaft('Tide-smoothed split oak trunk',roots,543)
 shaft('Companion spindrift spar',set_log(minor),654)
 for j,(i,deltas) in enumerate([
  (1,((-.27,-.19,.00,.21),(-.55,-.37,-.12,.155),(-.74,-.60,-.17,.105),(-.97,-.82,-.17,.060))),
  (1,((.25,-.13,.15,.23),(.47,-.34,.17,.145),(.56,-.55,.11,.085),(.65,-.79,.17,.027))),
  (0,((-.04,-.34,.16,.227),(-.13,-.56,.18,.160),(-.10,-.76,.13,.081),(.00,-.95,.09,.028))),
  (4,((-.24,.13,.16,.139),(-.46,.38,.18,.101),(-.66,.46,.19,.058),(-.83,.54,.27,.025))),
  (7,((.21,.04,.18,.152),(.37,.26,.30,.098),(.42,.51,.48,.052),(.53,.66,.45,.021))),
  (8,((-.11,.15,.14,.086),(-.28,.40,.19,.053),(-.37,.57,.21,.021))),
 ]):
  x,y,z,r=roots[i];bb=[(x,y,z,.27 if j<3 else .13)]
  for dx,dy,dz,r in deltas:
   a,b=x+dx,y+dy;c=max(z+dz,ground(a,b)+.5*r)
   bb.append((a,b,c,r))
  shaft(f'Bedded root or snapped branch {j+1:02d}',bb,721+j,14)
 for j,(x,y,l,r,dz) in enumerate(small):
  ang=(.43,1.36,.84,1.73,1.11,2.05,1.15,.35,1.91,1.39,.64,.92)[j]
  # Split the smaller debris into tapered ends, never spanning a sharp height jump.
  ch=[]
  for t,s in ((-.49,.4),(-.27,.91),(.05,1),(.30,.83),(.5,.38)):
   a=x+2*l*t*cos(ang);b=y+2*l*t*sin(ang);rr=r*s
   ch.append((a,b,ground(a,b)+rr*.54+dz-.031,rr))
  shaft(f'Low silver splinter {j+1:02d}',ch,1001+j,10)
 for j,(x,y,w,l) in enumerate(((-276.42,-97.09,.17,.23),(-276.55,-96.35,.14,.16),(-275.94,-94.30,.20,.14),(-275.50,-94.14,.23,.17),(-274.88,-92.75,.19,.14),(-273.24,-94.11,.24,.20),(-272.99,-91.87,.16,.17),(-274.82,-89.79,.29,.17))):
  N=9;V=[];h=.085+.045*sin(j*1.2);rng=Random(955+j);rr=[rng.uniform(.81,1.10) for _ in range(N)]
  for z,sc,dx in ((-.057,.88,0),(.014,1.03,0),(h,.57,.04)):
   for k in range(N):
    a=2*pi*k/N;x1=x+w*rr[k]*cos(a)*sc+dx;y1=y+l*rr[k]*sin(a)*sc
    V.append((x1,y1,ground(x1,y1)+z))
  F=[tuple(reversed(range(N)))]+[(i*N+k,i*N+(k+1)%N,(i+1)*N+(k+1)%N,(i+1)*N+k) for i in range(2) for k in range(N)]+[tuple(range(2*N,3*N))]
  mesh(f'Damp pebble flanking the drift {j+1:02d}',V,F,[7]+[7 if i%4 else 8 for i in range(2*N)]+[7])
def tri(o):
 d=o.data;d.calc_loop_triangles()
 return BVHTree.FromPolygons([v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
def qa():
 ns=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name)
 assert len(ns)==28,len(ns)
 for o in ns:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1e-6 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
 test=B=bvh(ns,R);shaftG=0;chips=0;cl=0;lim=0;buried=0
 trunk=next(o for o in ns if 'oak trunk' in o.name);T=tri(trunk)
 for o in ns:
  if 'snapped branch' in o.name:
   assert T.overlap(tri(o)),o.name
 for spec,label in ((mainp,'oak trunk'),(minor,'spindrift spar')):
  o=next(o for o in ns if label in o.name);c=bvh([o],R)
  for x,y,r,a in spec[1:-1]:
   h=ground(x,y)
   lo=c((x,y,h-.65),(0,0,1),.98);hi=c((x,y,h+1.56),(0,0,-1),1.56)
   assert lo and hi and .095<hi[0][2]-h<1.25,(x,y,lo,hi)
   buried+=lo[0][2]<h+.021;shaftG+=1
 assert buried>=10,buried
 for k,(x,y,*_) in enumerate(small):
  z=ground(x,y);q=test((x,y,z-.35),(0,0,1),.34)
  assert q and 'splinter' in q[1],(k,q)
  chips+=1
 for i in range(32):
  x=-277.02+.147*i
  for j in range(52):
   y=-98.55+.194*j
   z=ground(x,y);q=E((x,y,z+2.25),(0,0,-1),2.30)
   assert not q,(x,y,q);cl+=1
 for x in (-277.08,-271.15):
  for i in range(40):
   y=-98.45+.245*i;assert not test((x,y,12.9),(0,0,-1),11.6),(x,y);lim+=1
 return dict(stage='S543',closed_parts=len(ns),placed_primary_logs=2,verified_root_and_branch_joints=6,trunk_surface_probes=shaftG,trunk_bearing_probes=buried,grounded_splinter_centers=chips,legacy_exclusion_probes=cl,outside_strip_clearance=lim,old_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_digest']==h
if not verify:
 S['S543 West shore silver drift']='Weathered oak and a companion spar lie on a clear shingle shoulder; modeled grain, snapped roots and small lodged fragments are static scenery.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
