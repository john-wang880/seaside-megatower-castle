"""S534 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S534 | '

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
A=sys.argv[sys.argv.index('--')+1:]; out=Path(A[0]); verify='verify' in A
R=((-152,-127),(-36,-29),(20,28))
old=[o for o in S.objects if not o.name.startswith(P)]
ground=[o for o in old if o.name.startswith('V002 | western headland')]
G=bvh(ground,R); E=bvh([o for o in old if o not in ground and not o.name.startswith('Open sea |')],R)
targets=[(-148.3,-32.8,1.22,-.09),(-141.55,-32.9,1.43,.10),(-130.2,-32.6,1.12,-.13)]
def g(x,y):
 a=G((x,y,27.8),(0,0,-1),7.8);assert a,(x,y);return a[0][2]
def xy(x,y,a,u,v):
 return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
def station(x,y,a):
 return [(xy(x,y,a,u,v)) for u in (-.65,-.46,-.23,0,.23,.46,.65) for v in (-.46,-.30,-.15,0,.15,.30,.46)]
def clear_station(x,y,a):
 for X,Y in station(x,y,a):
  gz=g(X,Y)
  if abs(gz-g(x,y))>.21 or E((X,Y,gz+2),(0,0,-1),2.08):return False
 return True
markers=[]
for x,y,h,a in targets:
 cand=[(dx,dy) for dx in (0,.32,-.32,.64,-.64,.96,-.96,1.28,-1.28) for dy in (0,-.36,-.72,-1.08,-1.44)]
 dx,dy=next((dx,dy) for dx,dy in sorted(cand,key=lambda p:p[0]**2+p[1]**2) if clear_station(x+dx,y+dy,a))
 markers.append((x+dx,y+dy,h,a))
print('LOCATIONS',markers,flush=True)
def build():
 C=bpy.data.collections.new(P+'Three inlaid slate trail markers above the western aspen glade');S.collection.children.link(C)
 M=[]
 for n,col,met in [('weathered blue slate',(.179,.243,.258),0),('grey green slate planes',(.280,.347,.342),0),('slate dark bedding',(.119,.167,.182),0),('calcite inlay',(.77,.69,.50),0),('verdigris bronze',(.214,.416,.369),.42),('worn pale star',(.90,.79,.56),0)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=met;bs.inputs['Roughness'].default_value=.71
  M.append(m)
 for i,(x,y,h,a) in enumerate(markers):
  z=g(x,y)
  def piece(name,V,F,K):
   b=bpy.data.meshes.new(P+name);b.from_pydata([(*xy(x,y,a,u,v),z+w) for u,v,w in V],[],F);b.update()
   for m in M:b.materials.append(m)
   for f,k in zip(b.polygons,K):f.material_index=k
   bm=bmesh.new();bm.from_mesh(b);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(b);bm.free()
   o=bpy.data.objects.new(P+name,b);C.objects.link(o)
  def stack(label,rings,mat):
   V=[];F=[];K=[]
   for j,(z0,w,d,dx,dy,tilt) in enumerate(rings):
    # Offset corners leave broad tool-split faces rather than round boulders.
    outline=[(-.82,-1),( .65,-1),(1,-.69),(1,.66),(.71,1),(-.72,1),(-1,.66),(-1,-.69)]
    for k,(u,v) in enumerate(outline):
     V.append((u*w+dx,v*d+dy,z0+tilt*u))
    if j:
     for k in range(8):
      l=(k+1)%8;F.append((8*(j-1)+k,8*(j-1)+l,8*j+l,8*j+k));K.append((mat+((k+j+i)%4==0))%3)
   F.extend((tuple(reversed(range(8))),tuple(len(V)-8+k for k in range(8))));K.extend((mat,(mat+1)%3))
   piece(f'Marker {i+1} | '+label,V,F,K)
  stack('buried footing and dressed plinth',[(-.34,.68,.47,0,0,0),(.12,.68,.47,0,0,.045),(.25,.55,.38,.016,0,.035)],0)
  stack('tall faceted slate shaft',[(.19,.46,.282,0,0,.022),(.34,.48,.282,-.027,0,.015),(h-.15,.391,.282,.024*(-1)**i,0,.059),(h-.04,.32,.26,.041*(-1)**i,-.014,.062)],0)
  stack('thick slate saddle cap',[(h-.14,.40,.32,.021,0,.058),(h-.027,.49,.365,.012,.01,.067),(h+.10,.42,.297,.04,-.02,.078),(h+.135,.34,.245,.07,-.043,.055)],1)
  def inset(name,poly,front,depth,mat):
   n=len(poly); V=[(u,v,w) for v in (front-depth,front) for u,w in poly];F=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
   piece(f'Marker {i+1} | '+name,V,F,[mat]*len(F))
  c=.68*h
  for s in (-1,1):
   inset('bronze compass backplate '+str(s),[(0,c-.23),(.257,c),(.14,c+.12),(0,c+.25),(-.257,c)],s*.302,(.049 if s>0 else -.049),4)
   # Arrow along the high contour, with separate light center and tail.
   d=s
   inset('calcite trail arrow '+str(s),[(d*u,c+w) for u,w in [(-.154,-.025),(.021,-.025),(.002,-.106),(.178,0),(.002,.106),(.021,.025),(-.154,.025)]],s*.323,(.029 if s>0 else -.029),5)
   inset('thin horizontal sill '+str(s),[(-.246,.387),(.246,.395),(.235,.424),(-.230,.417)],s*.293,(.036 if s>0 else -.036),3)
def qa():
 obs=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name); assert len(obs)==27,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1e-6 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
 N=bvh(obs,R); seats=clear=face=0
 for x,y,h,a in markers:
  z=g(x,y)
  for X,Y in station(x,y,a):
   gz=g(X,Y);q=E((X,Y,gz+2),(0,0,-1),2.08);assert not q,(X,Y,q);clear+=1
  for u in (-.42,-.21,0,.21,.42):
   for v in (-.30,-.15,0,.15,.30):
    X,Y=xy(x,y,a,u,v);gz=g(X,Y);q=N((X,Y,gz-.68),(0,0,1),.82);assert q and q[0][2]<gz-.065,(X,Y,q,gz);seats+=1
  for s in (-1,1):
   for u in (-.10,-.03,.07):
    X,Y=xy(x,y,a,u,s*.53);D=(s*sin(a),-s*cos(a),0)
    q=N((X,Y,z+.68*h),D,.4);assert q and 'calcite trail arrow' in q[1],q;face+=1
 corridor=0
 for y in (-31.50,-31.15,-30.80,-30.45,-30.10):
  for k in range(73):
   x=-150.5+k*.29;assert not N((x,y,27.7),(0,0,-1),6),(x,y);corridor+=1
 return dict(stage='S534',waymarkers=3,closed_parts=len(obs),checked_buried_seats=seats,older_feature_clearance_probes=clear,readable_arrow_probes=face,open_contour_probes=corridor,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S534 West headland waymarkers']='Three double-faced blue slate trail markers above the aspen glade, with pale directional inlays and the open contour lane preserved. Static scenery.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
