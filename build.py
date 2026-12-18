"""S455 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S455 | '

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
from math import sin,cos,pi,tau,sqrt
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((20.2,26.1),(64.7,69.30),(28.90,31.60))
old=[o for o in S.objects if not o.name.startswith(P)]
O=bvh(old,R)
points=[(22.755,65.59),(22.974,66.43),(22.833,67.30),(23.018,68.12)]
def build():
 C=bpy.data.collections.new(P+'Guest study divider | folded oak and flax');S.collection.children.link(C)
 colors=(('Fumed oak',(.292,.172,.086)),('Waxed oak chamfer',(.502,.321,.159)),('Ochre aged bronze',(.497,.362,.181)),('Plain ecru linen',(.565,.459,.318)),('Warm sand threads',(.616,.503,.365)),('Muted tidal blue',(.248,.397,.376)),('Twilight blue inner thread',(.176,.294,.297)),('Pale linen insert',(.703,.599,.432)),('Honeyed edge yarn',(.649,.420,.202)),('Recessed teak color',(.209,.119,.069)))
 M=[]
 for nm,c in colors:
  m=bpy.data.materials.new(P+nm);m.diffuse_color=(*c,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.74;M.append(m)
 def add(n,V,F,K):
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 def loft(n,sections,mats):
  N=len(sections[0]);V=sum(sections,[]);F=[tuple(range(N))];K=[mats[0]]
  for r in range(len(sections)-1):
   for k in range(N):
    a=r*N+k;b=r*N+(k+1)%N;F.append((a,b,b+N,a+N));K.append(mats[min(r+1,len(mats)-1)])
  F.append(tuple(range(len(V)-N,len(V))));K.append(mats[-1]);add(n,V,F,K)
 def ring(a,b,c,d,e):
  return [(a+e,c),(b-e,c),(b,c+e),(b,d-e),(b-e,d),(a+e,d),(a,d-e),(a,c+e)]
 for j,(a,b) in enumerate(zip(points[:-1],points[1:]),1):
  dx=b[0]-a[0];dy=b[1]-a[1];L=sqrt(dx*dx+dy*dy);dx/=L;dy/=L
  def p(s,u,z,origin=a,follow=True):
   y=origin[1]+dy*s-dx*u
   return (origin[0]+dx*s+dy*u,y,z+(.018+.053*(y-65.59) if follow else 0))
  def box(n,l,r,u,v,z,w,k,e=.009,follow=True):
   H=ring(l,r,u,v,e);loft(f'{j} '+n,[[p(t,q,h,follow=follow) for t,q in H] for h in (z,w)],k)
  for l,r in ((.008,.064),(L-.064,L-.008)):
   box('taper eased standing frame stile',l,r,-.043,.043,29.078,30.740,[0,0,1])
   for u in (-1,1):
    box('shallow oak linen slip bead',l+.012,r-.012,min(u*.039,u*.051),max(u*.039,u*.051),29.30,30.65,[1,1,1],.004)
  for low,high in ((29.220,29.276),(29.475,29.525),(30.660,30.724)):
   box('beveled panel cross rail',.051,L-.051,-.047,.047,low,high,[0,0,1],.016)
  box('dark field beneath upper cap',.066,L-.066,-.042,.042,30.710,30.751,[9,0,1])
  box('shaped cap arris',.003,L-.003,-.058,.058,30.737,30.776,[1,1,1],.022)
  box('solid lower kickfield',.053,L-.053,-.029,.029,29.267,29.487,[0,9,1])
  for u in (-1,1):
   box('lower oak kickfield lift',.074,L-.074,min(u*.024,u*.037),max(u*.024,u*.037),29.293,29.453,[9,0,1],.005)
  # Two sagged faces that follow a tight, repeated handloom diamond and a woven perimeter.
  A,B=56,79;J=A+1;N=J*(B+1);V=[];F=[];K=[]
  for side in (-1,1):
   for h in range(B+1):
    t=h/B
    for k in range(A+1):
     f=k/A;u=.023+(sin(pi*f)*sin(pi*t))*(.011+.004*sin(3*pi*t+j)*sin(pi*f)+.0015*sin(k*1.19+h*.43))
     V.append(p(.057+(L-.114)*f,side*u,29.512+1.155*t))
  for r in range(B):
   for k in range(A):
    u=(k+.5)/A;t=(r+.5)/B;d=abs((u*3)%1-.5)+abs((t*4)%1-.5)
    m=3+(1 if (k+3*r)%7==0 else 0)
    if min(u,1-u,t,1-t)<.026:m=5
    elif min(u,1-u,t,1-t)<.044:m=8
    elif .38<d<.47:m=5
    elif .30<d<.38 and (r+k)%3:m=6
    elif d<.115:m=7
    elif .47<d<.53 and (r+k)%3==1:m=7
    a=r*J+k;b=a+J
    F.extend(((a,a+1,b+1,b),(N+a,N+b,N+b+1,N+a+1)));K.extend((m,m))
  I=list(range(J))+[r*J+A for r in range(1,B+1)]+[B*J+k for k in range(A-1,-1,-1)]+[r*J for r in range(B-1,0,-1)]
  for k,h in zip(I,I[1:]+I[:1]):F.append((k,h,h+N,k+N));K.append(8)
  add(f'{j} continuous double-faced inlaid flax field',V,F,K)
  for z in (29.35,30.43):
   for s in (.069,L-.069):
    for u in (-1,1):box('bronze knuckle leaf',s-.031,s+.031,min(u*.036,u*.056),max(u*.036,u*.056),z,z+.076,[2,2,2],.007)
  # A crosswise bottom shoe gives each leaf a real floor bearing.
  for i,s in enumerate((.152,L-.154)):
   H=ring(s-.091,s+.091,-.169,.169,.034)
   H1=ring(s-.059,s+.059,-.077,.077,.018)
   xx,yy,_=p(s,0,0)
   q=O((xx,yy,29.35),(0,0,-1),.46);assert q,(xx,yy)
   g=q[0][2];assert 28.99<=g<=29.29,(g,q)
   loft(f'{j}.{i+1} socket and splayed foot',[[p(t,v,z,follow=False) for t,v in K] for K,z in ((H,g-.025),(H,g+.024),(H1,max(g+.047,29.128)),(H1,max(g+.065,29.17)))],[9,0,1,0])
   box('heel tenon',s-.036,s+.036,-.040,.040,max(g+.057,29.153),max(g+.093,p(s,0,29.236)[2]),[0,0,1],follow=False)
 for i,(x,y) in enumerate(points[1:-1],1):
  for z in (29.371+.018+.053*(y-65.59),30.452+.018+.053*(y-65.59)):
   sections=[[(x+.024*cos(n*tau/14),y+.024*sin(n*tau/14),a) for n in range(14)] for a in (z-.034,z+.043)]
   loft(f'{i} fixed brass hinge barrel',sections,[2,2,2])
def qa():
 V=[o for o in S.objects if o.name.startswith(P)]
 assert len(V)==85,len(V)
 for o in V:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-7,o.name;bm.free()
 T=bvh(V,R);bear=screen=clair=0
 for j,(a,b) in enumerate(zip(points[:-1],points[1:]),1):
  dx=b[0]-a[0];dy=b[1]-a[1];L=sqrt(dx*dx+dy*dy);dx/=L;dy/=L
  for s in (.152,L-.154):
   x=a[0]+s*dx;y=a[1]+s*dy
   p=O((x,y,29.35),(0,0,-1),.46);assert p,(x,y)
   q=T((x,y,p[0][2]-.034),(0,0,1),.028)
   assert q and 'splayed foot' in q[1] and abs(p[0][2]-q[0][2]-.025)<.002,(p,q);bear+=1
  for v in (.17,.27,.41,.53,.69,.82):
   x=a[0]+v*L*dx;y=a[1]+v*L*dy
   for z in (29.73,29.91,30.09,30.29,30.55):
    q=T((x-.20*dy,y+.20*dx,z),(dy,-dx,0),.41);assert q and 'flax field' in q[1],q;screen+=1
 for y in (64.95,65.12,65.34,68.40,68.62,68.83,69.06):
  for z in (29.05,29.22,29.53,29.89,30.30,30.63):
   assert not T((21.58,y,z),(1,0,0),3.92),(y,z);clair+=1
 for x in (22.31,22.43,23.30,23.43,23.65,23.88,24.03):
  for z in (29.026,29.11,29.41,29.61,30.16):
   assert not T((x,65.25,z),(0,1,0),3.05),(x,z);clair+=1
 return dict(stage='S455',closed_parts=len(V),grounded_shoes=bear,screen_samples=screen,unobstructed_end_and_side_checks=clair,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S455 guest study fold']='Three low, patterned flax screens between study and guest bed in a gentle zigzag, set forward of the transom with the foot and head routes left open.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,ensure_ascii=True,indent=2)+'\n')
