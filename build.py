"""S477 ceramic bearings and tide legends on atlas wall."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S477 | '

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
from math import pi,sin,cos
from mathutils.geometry import tessellate_polygon
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((26.03,27.32),(52.37,56.33),(41.30,42.34))
old=[ob for ob in S.objects if not ob.name.startswith(P)]
wall=bvh([ob for ob in old if ob.name.startswith('S108 | joined three-profile')],R)
centers=(52.833,55.925);Z=41.816
def build():
 C=bpy.data.collections.new(P+'Atlas wall | wind bearing and tide sequence');S.collection.children.link(C)
 defs=[('Shell-lime mounting bed',(.476,.428,.342),.84),('Carved creamy shellstone',(.566,.513,.402),.71),('Glaze dark teal',(.092,.248,.263),.36),('Marine green enamel',(.160,.354,.331),.44),('Chased antique brass',(.507,.340,.146),.43),('Pale gold mussel edge',(.616,.509,.291),.42),('Indigo enamel',(.123,.188,.257),.45),('Silvery shallow water',(.329,.489,.480),.41)]
 M=[]
 for n,col,rough in defs:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.use_nodes=True
  s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*col,1);s.inputs['Roughness'].default_value=rough
  if n.startswith(('Chased','Pale')):s.inputs['Metallic'].default_value=.54
  M.append(m)
 labels=('Wind compass','Tide dial')
 def panel(i,name,V,F,ms):
  nm=P+labels[i]+' | '+name;me=bpy.data.meshes.new(nm);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p,j in zip(me.polygons,ms):p.material_index=j
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
  ob=bpy.data.objects.new(nm,me);C.objects.link(ob)
 def field(i,name,parts):
  V=[];F=[];Ms=[]
  for x,X,ring,m in parts:
   n=len(ring);p=len(V);V.extend((a,centers[i]+y,Z+z) for a in (x,X) for y,z in ring)
   for u in range(n):
    v=(u+1)%n;F.append((p+u,p+v,p+v+n,p+u+n));Ms.append(m)
   qs=[Vector((x,yy,zz)) for yy,zz in ring];ix={tuple(v):j for j,v in enumerate(qs)}
   for f in tessellate_polygon([qs]):
    d=[v if isinstance(v,int) else ix[tuple(v)] for v in f]
    F.extend([tuple(p+v for v in d[::-1]),tuple(p+n+v for v in d)]);Ms.extend([m,m])
  panel(i,name,V,F,Ms)
 def cham(y,z,c):
  return [(-y+c,-z),(y-c,-z),(y,-z+c),(y,z-c),(y-c,z),(-y+c,z),(-y,z-c),(-y,-z+c)]
 def circ(r,n=48):
  return [(r*cos(2*pi*j/n),r*sin(2*pi*j/n)) for j in range(n)]
 def ring(i,n,V0,mats):
  V=[];F=[];K=[];N=len(V0[0][1])
  for x,p in V0:V.extend((x,centers[i]+y,Z+z) for y,z in p)
  for k in range(len(V0)):
   r=((k+1)%len(V0))*N
   for u in range(N):
    v=(u+1)%N
    F.append((k*N+u,k*N+v,r+v,r+u));K.append(mats[k])
  panel(i,n,V,F,K)
 for i in range(2):
  field(i,'wall-keyed lime bed',[(26.266,26.309,cham(.333,.387,.097),0)])
  ring(i,'splayed carved octagonal frame',[(26.301,cham(.335,.389,.098)),(26.342,cham(.335,.389,.098)),(26.368,cham(.312,.366,.088)),(26.376,cham(.282,.337,.080)),(26.350,cham(.266,.316,.071)),(26.300,cham(.266,.316,.071))],[0,1,1,5,0,0])
  field(i,'glazed enamel field behind ring',[(26.305,26.354,cham(.284,.337,.079),2)])
  ring(i,'thin chased brass circle',[(26.351,circ(.257)),(26.369,circ(.257)),(26.371,circ(.252)),(26.371,circ(.239)),(26.353,circ(.239))],[4,5,4,4,4])
  B=[];C1=[]
  for j in range(32):
   th=j*2*pi/32;c=cos(th);s=sin(th)
   def dot(r,h):return(r*c-h*s,r*s+h*c)
   d=.211 if j%8==0 else (.219 if j%4==0 else .227)
   k=.0048 if j%4==0 else .0029
   B.append((26.354,26.365,[dot(d,-k),dot(.236,-k),dot(.236,k),dot(d,k)],5 if j%4==0 else 7))
  for j in (0,1,2,3):
   y=(-1,1,1,-1)[j]*.221;z=(-1,-1,1,1)[j]*.268
   B.append((26.354,26.370,[(y-.015,z),(y,z-.022),(y+.015,z),(y,z+.022)],4))
  if i==0:
   for j in range(8):
    t=j*pi/4;c=cos(t);s=sin(t);d=.191 if j%2==0 else .139
    def f(r,w):return(r*c-w*s,r*s+w*c)
    B.append((26.354,26.372,[f(.028,0),f(.068,-.018),f(d,0)],4))
    B.append((26.354,26.372,[f(.028,0),f(d,0),f(.068,.018)],5 if j%2==0 else 7))
   B.append((26.355,26.378,circ(.039,20),4));B.append((26.376,26.383,circ(.025,16),7))
  else:
   for j in range(4):
    a=-.172+j*.089;z0=-.095+.022*sin(j*pi/2)
    for k in range(10):
     y=a+k*.0082;Y=a+(k+1)*.0082
     lo=lambda t:z0+.023*sin(k*0+t*.92+j*.61)
     B.append((26.354,26.365,[(y,lo(k)),(Y,lo(k+1)),(Y,lo(k+1)+.011),(y,lo(k)+.011)],7 if j%2==0 else 3))
    def moon(r,n=24):
     return [(a+.040+r*cos(2*pi*k/n),.071+r*sin(2*pi*k/n)) for k in range(n)]
    B.append((26.354,26.368,moon(.030),5));B.append((26.368,26.372,[(y+(.012 if j in (0,2) else -.012),z) for y,z in moon(.021)],6 if j!=1 else 7))
   for k,z in enumerate((-.159,-.018,.152)):
    B.append((26.354,26.366,[(-.185,z-.003),(.185,z-.003),(.185,z+.003),(-.185,z+.003)],3 if k%2==0 else 4))
  field(i,'hand-set indicators and vitreous insets',B)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==10,len(obs)
 for ob in obs:
  bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_contiguous and e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-9,ob.name;bm.free()
  for v in ob.data.vertices:
   x,y,z=v.co;assert 26.262<x<26.385 and 41.421<z<42.210 and (52.494<y<53.171 or 55.587<y<56.263),(x,y,z)
 G=bvh(obs,R);bed=clear=0
 for t in centers:
  for iy in range(11):
   for iz in range(18):
    y=t-.225+iy*.045;z=Z-.260+iz*.030
    h=wall((26.58,y,z),(-1,0,0),.51)
    q=G((26.21,y,z),(1,0,0),.18)
    assert h and q and abs(h[0][0]-26.29)<.001 and q[0][0]<26.279,(h,q);bed+=1
 for iy in range(103):
  y=53.212+.022*iy
  for j in range(17):
   z=41.371+.051*j
   assert not G((27.18,y,z),(-1,0,0),.96);clear+=1
 return dict(stage='S477',flanking_enamel_legends=2,closed_panels_and_inserts=len(obs),lime_bed_seating_probes=bed,original_atlas_reading_probes=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S477 Atlas wind and tide legends']='A paired wind compass and tide dial rise in shallow sea-green enamel on either flank of the existing west-headland relief. The old maps, shelves, and lanterns remain in use.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
