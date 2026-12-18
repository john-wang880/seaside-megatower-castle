"""S465 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S465 | '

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
from math import pi,cos,sin
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
C=None;M=[]
DZ=.140
def X(x):return 27.514+(x-27.458)*.854
def material(n,rgb,rough=.7,metal=0):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def mesh(n,V,F,K,bev=0):
 m=bpy.data.meshes.new(P+n);m.from_pydata([(X(x),y,z+DZ) for x,y,z in V],[],F)
 for q in M:m.materials.append(q)
 for p,k in zip(m.polygons,K):p.material_index=k
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o)
 if bev:
  q=o.modifiers.new('Hand softened arris','BEVEL');q.width=bev;q.segments=3
  o.modifiers.new('Corner normals','WEIGHTED_NORMAL')
 return o
def block(n,x,y,z,k,bev=.002):
 V=[(i,j,l) for l in z for i,j in ((x[0],y[0]),(x[1],y[0]),(x[1],y[1]),(x[0],y[1]))]
 F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 return mesh(n,V,F,[k]*6,bev)
def contour(x,y,r,z,dx=0):
 return [(ix+r*cos((a+j/4)*pi/2),iy+r*sin((a+j/4)*pi/2),z+dx) for a,(ix,iy) in enumerate(((x[1]-r,y[1]-r),(x[0]+r,y[1]-r),(x[0]+r,y[0]+r),(x[1]-r,y[0]+r))) for j in range(5)]
def ringed(n,R,K):
 N=len(R[0]);F=[tuple(range(N-1,-1,-1))];I=[K[0]]
 for i in range(len(R)-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;F.append((a,b,b+N,a+N));I.append(K[i])
 F.append(tuple(range(N*(len(R)-1),N*len(R))));I.append(K[-1])
 return mesh(n,[v for L in R for v in L],F,I)
def tube(n,points,r,k):
 V=[];F=[];N=10
 for j,o in enumerate(points):
  u=(Vector(points[min(j+1,len(points)-1)])-Vector(points[max(0,j-1)])).normalized();a=u.cross(Vector((1,0,0)))
  if a.length<.1:a=u.cross(Vector((0,1,0)))
  a.normalize();b=u.cross(a)
  V.append([Vector(o)+r*(a*cos(2*pi*i/N)+b*sin(2*pi*i/N)) for i in range(N)])
 return ringed(n,V,[k]*len(V))
def build():
 global C,M
 C=bpy.data.collections.new(P+'S109 robe arch | lift-out drying deck and stone drip tray');S.collection.children.link(C)
 M=[material('Glazed dusk slate',(.117,.211,.224),.44),material('Sea-green vitreous liner',(.118,.354,.325),.36),material('Warmed waxed oak',(.353,.176,.074)),material('Oak alternating rail',(.284,.128,.047)),material('Soft-dark cast bronze',(.268,.164,.062),.35,.65),material('Ivory faience tide marker',(.68,.55,.35),.32)]
 R=[contour((27.475,27.912),(59.735,60.766),.045,29.126),contour((27.46,27.925),(59.716,60.783),.052,29.146),
    contour((27.458,27.927),(59.713,60.786),.054,29.284),contour((27.471,27.913),(59.728,60.771),.050,29.303),
    contour((27.51,27.875),(59.773,60.729),.046,29.303),contour((27.536,27.849),(59.798,60.704),.041,29.165)]
 ringed('Continuous rolled lip and genuine hollow catch tray',R,[0,0,0,0,1,1])
 for side,x in enumerate((27.556,27.832)):
  block('Lift-out rack under-bearer '+str(side),(x-.011,x+.011),(59.81,60.689),(29.174,29.213),3)
 for i in range(9):
  y=59.842+i*.1026
  block('Rounded oak drip slat %02d'%i,(27.533,27.854),(y-.029,y+.029),(29.211,29.253),2+i%2,.005)
 for j,(y,s) in enumerate(((59.818,-1),(60.681,1))):
  # Open curved solid lift loops terminate in the end slats.
  points=[(27.622+.139*k/16,y+s*.030*sin(pi*k/16),29.245+.029*sin(pi*k/16)) for k in range(17)]
  tube('Bronze pull for lifting the deck '+str(j),points,.006,4)
 for i in range(7):
  y=59.831+i*.135
  x1=27.930
  V=[(x,y1,z) for x in (27.925,x1) for y1,z in ((y-.032,29.244),(y,29.224),(y+.032,29.244),(y,29.264))]
  mesh('Inlaid ivory tide mark %02d'%i,V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[5]*6)
def qa():
 objs=[o for o in S.objects if o.name.startswith(P)];assert len(objs)==21,len(objs)
 for o in objs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 27.51<x<27.925 and 59.705<y<60.79 and 29.265<z<29.45,(o.name,tuple(v.co))
 FENCEBOX=((27.31,29.45),(59.45,61),(29.00,31.0))
 F=bvh([o for o in S.objects if o.name.startswith(('S89 |','S109 |','S295 |')) and not o.name.startswith(P)],FENCEBOX);N=bvh(objs,FENCEBOX)
 bearings=0
 for x in map(X,(27.55,27.65,27.75,27.83)):
  for y in (59.82,59.99,60.25,60.49,60.68):
   t=F((x,y,30.86),(0,0,-1),1.79)
   q=N((x,y,29.24),(0,0,1),.06)
   assert t and 'robe and coat arch' in t[1] and abs(t[0][2]-29.268)<.002 and q and q[0][2]<29.269,(t,q)
   bearings+=1
 gaps=0
 for i in range(8):
  y=59.842+(i+.5)*.1026
  for x in map(X,(27.592,27.640,27.705,27.763,27.798)):
   q=N((x,y,29.54),(0,0,-1),.35)
   assert q and 'hollow catch tray' in q[1] and q[0][2]<29.326,q
   gaps+=1
 for i in range(25):
  y=59.47+i*.063
  for j in range(21):
   x=27.96+j*.071
   assert not N((x,y,29.7),(0,0,-1),.70)
 return dict(stage='S465',open_tray=1,removable_oak_deck_slats=9,closed_mesh_components=len(objs),threshold_bearings=bearings,drain_gap_probes=gaps,unobstructed_approach_probes=525,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S465 Robe arch drip tray']='A glazed drip trough and open lift-out oak deck beneath the existing S109 robe rod keep wet footwear away from the dry linen bay. The floor route, robe clearance and privacy are unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
