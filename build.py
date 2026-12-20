"""S511 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S511 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-71.7,-68.25),(-24.30,-20.82),(19.70,22.91))
old=[o for o in S.objects if not o.name.startswith(P)]
posts=[o for o in old if o.name.startswith('S453 |') and 'carved oak post' in o.name]
Post=bvh(posts,R)
Floor=bvh([o for o in old if o.name.startswith(('S97 | contour walk','S97 | entry stair','S98 | restored','S98 | recessed'))],R)
xs=(-70.82,-69.02)
sides=[('South',-24.02,1),('North',-21.15,-1)]
def rail(x,y,s):
 u=(x+71.19)/2.61
 rise=21.262-.144*u
 k=min(1,(u/.156),((1-u)/.18));k=max(0,k)
 return Vector((x,y+s*(.26+.105*u+.038*sin(u*pi)-.038*(1-k)**2),rise-.117*(1-k)**2))
def mount(x,y,s):
 q=rail(x,y,s);z=q.z-.163
 p=Post((x,y+s*.52,z),(0,-s,0),.62);assert p and 'carved oak post' in p[1],(x,y,s,z,p)
 return (q,p[0][1],z)
def add(a,vs,fs,m,skin=False):
 k=len(a[0]);a[0].extend(vs);a[1].extend(tuple(i+k for i in f) for f in fs);a[2].extend([m]*len(fs));a[3].extend([skin]*len(fs))
def tube(a,pts,radii,m,orientation,steps=20):
 rings=[]
 for i,p in enumerate(pts):
  t=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
  v=t.cross(orientation).normalized();w=t.cross(v).normalized()
  ry,rz=radii[i]
  rings.extend([tuple(p+ry*cos(2*pi*k/steps)*v+rz*sin(2*pi*k/steps)*w) for k in range(steps)])
 f=[tuple(reversed(range(steps)))]
 for i in range(len(pts)-1):
  for j in range(steps):
   x=i*steps+j;y=i*steps+(j+1)%steps
   f.append((x,y,y+steps,x+steps))
 f.append(tuple(range(len(rings)-steps,len(rings))))
 add(a,rings,f,m,True)
def build():
 col=bpy.data.collections.new(P+'Paired handholds under the west contour hood');S.collection.children.link(col)
 mats=[]
 for n,rgb in [('caramel oiled chestnut',(.417,.229,.100)),('bronze verdigris',(.212,.344,.294)),('rubbed bronze pins',(.467,.343,.153)),('brown inset fittings',(.280,.237,.124))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1)
  m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=.64 if n.startswith('caramel') else .51
  mats.append(m)
 def mesh(name,a):
  me=bpy.data.meshes.new(P+name);me.from_pydata(a[0],[],a[1]);me.update();assert not me.validate()
  for m in mats:me.materials.append(m)
  for p,ix,sm in zip(me.polygons,a[2],a[3]):p.material_index=ix;p.use_smooth=sm and len(p.vertices)==4
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
  o=bpy.data.objects.new(P+name,me);col.objects.link(o)
 for n,y,s in sides:
  A=[[],[],[],[]]
  knots=[.0,.004,.010,.021]+[i/68 for i in range(2,67)]+[.979,.990,.996,1.]
  points=[rail(-71.19+2.61*t,y,s) for t in knots]
  radii=[((.014+.038*min(1,(min(t,1-t)/.022)**.56)),(.011+.029*min(1,(min(t,1-t)/.022)**.56))) for t in knots]
  tube(A,points,radii,0,Vector((0,0,1)),28)
  mesh(n+' continuous weather-smoothed chestnut grip',A)
  A=[[],[],[],[]]
  for x in xs:
   q,py,z=mount(x,y,s)
   def point(yy,zz):return Vector((x,yy,zz))
   # Oval bearing plate seats on existing post face; centerline curls into the underside of the grip.
   tube(A,[point(py-s*.016,z),point(py+s*.003,z),point(py+s*.012,z)],[(.039,.082),(.051,.093),(.044,.081)],1,Vector((0,0,1)),24)
   D=[(py+s*.007,z),(py+s*.045,z+.003),(py+s*.097,z+.011),(py+s*.157,z+.038),(q.y-s*.027,q.z-.066),(q.y-s*.006,q.z-.033),(q.y,q.z-.012)]
   tube(A,[point(*p) for p in D],[(.026,.022),(.029,.023),(.031,.024),(.028,.023),(.025,.023),(.024,.023),(.026,.024)],1,Vector((1,0,0)),20)
   for off in (-.055,.054):
    tube(A,[point(py-s*.026,z+off),point(py+s*.006,z+off),point(py+s*.019,z+off)],[(.011,.011),(.014,.014),(.010,.010)],2,Vector((0,0,1)),16)
  mesh(n+' pair of curved bronze post joins',A)
def qa():
 ob=[o for o in S.objects if o.name.startswith(P)];assert len(ob)==4
 for o in ob:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>0,o.name;b.free()
  assert all(-71.255<v.co.x<-68.51 and -24.07<v.co.y<-21.102 and 20.84<v.co.z<21.33 for v in o.data.vertices),o.name
 H=bvh(ob,R);route=grip=board=seat=join=0
 for n,y,s in sides:
  W=bvh([o for o in ob if n in o.name and 'chestnut' in o.name],R)
  M=bvh([o for o in ob if n in o.name and 'bronze' in o.name],R)
  for k in range(62):
   x=-71.167+.042*k;q=rail(x,y,s)
   h=W((x,q.y,q.z+.072),(0,0,-1),.12);assert h and h[0][2]>q.z+.008,(n,x,h)
   grip+=1
   g=Floor((x,-22.57,21.0),(0,0,-1),1.29)
   if g:
    assert .78<q.z-g[0][2]<1.24,(n,x,q,g)
    board+=1
  for x in xs:
   q,py,z=mount(x,y,s)
   for off in (-.055,-.028,0,.028,.054):
    h=M((x,py-s*.041,z+off),(0,s,0),.12)
    assert h and (py-h[0][1])*s>.005,(n,x,off,h,py);seat+=1
   for ox in (-.010,0,.010):
    h=M((x+ox,q.y,q.z+.024),(0,0,-1),.118)
    g=W((x+ox,q.y,q.z-.078),(0,0,1),.105)
    assert h and g and h[0][2]>g[0][2]+.007,(n,x,h,g);join+=1
 for j in range(41):
  x=-71.32+j*.074
  for i in range(31):
   y=-23.43+i*.056
   assert not H((x,y,22.15),(0,0,-1),2.33),(x,y)
   route+=1
 assert board>=90,board
 return dict(stage='S511',closed_batches=4,continuous_grips=2,grip_length_m=2.61,metal_to_post_overlap_probes=seat,metal_to_grip_overlap_probes=join,continuous_grip_probes=grip,stair_height_relationship_samples=board,protected_approach_probes=route,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S511 West weather hood handrails']='Two continuous rails, paired curved bronze mounts on existing posts, and clear approach at the S97 contour stair. Static architectural model.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
