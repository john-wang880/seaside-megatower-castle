"""S448 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S448 | '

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
from math import sin,cos,pi,tau
out=Path(sys.argv[sys.argv.index('--')+1]);verify=sys.argv[-1]=='verify'
R=((11.3,22.8),(53.72,56.61),(28.95,31.28))
E=[o for o in S.objects if not o.name.startswith(P)]
O=bvh([o for o in E if o.name.startswith(('S89 |','S157 |','S326 |','S281 |'))],R)
def build():
 C=bpy.data.collections.new(P+'North domestic crosshall | built-in limestone and oak pause seat');S.collection.children.link(C)
 M=[]
 for n,c,r,metal in (('Warm shell limestone',(.583,.509,.407),.77,0),('Polished stone arris',(.684,.617,.489),.63,0),('Deep shaded limestone',(.417,.365,.300),.85,0),('Honey-oak slats',(.425,.278,.145),.57,0),('Oak end grain',(.568,.384,.211),.69,0),('Blue-green fired tile',(.167,.379,.357),.42,0),('Glazed celadon slip',(.304,.526,.466),.37,0),('Dulled bronze',(.491,.354,.192),.43,.55)):
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal;M.append(m)
 def add(n,V,F,K):
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(P+n,me);C.objects.link(ob)
 def loft(n,S,K):
  L=len(S[0]);V=sum(S,[]);F=[tuple(range(L))];mat=[K[0]]
  for j in range(len(S)-1):
   for k in range(L):
    a=j*L+k;b=j*L+(k+1)%L
    F.append((a,b,b+L,a+L));mat.append(K[min(j+1,len(K)-1)])
  F.append(tuple(range(len(V)-L,len(V))));mat.append(K[-1]);add(n,V,F,mat)
 def ring(a,b,c,d,e):return [(a+e,c),(b-e,c),(b,c+e),(b,d-e),(b-e,d),(a+e,d),(a,d-e),(a,c+e)]
 def slab(n,a,b,c,d,z,Z,k,bevel=.012,al=None):
  H=ring(a,b,c,d,bevel);loft(n,[[(x,y,v) for x,y in H] for v in (z,Z)],[k,k if al is None else al,k])
 def face(n,a,b,z,Z,y,Y,k,e=.009):
  H=ring(a,b,z,Z,e);loft(n,[[(x,q,z0) for x,z0 in H] for q in (y,Y)],[k,k,k])
 for j,x in enumerate((15.41,16.27,17.13),1):
  S0=[]
  for z,ry,f in [(28.982,56.142,.131),(29.043,56.142,.131),(29.072,56.166,.115),(29.234,56.159,.102),(29.326,56.100,.116),(29.410,56.004,.137),(29.453,55.947,.153),(29.487,55.947,.153)]:
   S0.append([(u,v,z) for u,v in ring(x-f,x+f,ry,56.316,.024)])
  loft(f'Carved floor-to-wall corbel {j}',S0,[2,1,0,0,0,1,0,1])
  slab(f'Dressed upper capital {j}',x-.16,x+.16,55.939,56.31,29.482,29.526,1,.021,0)
  slab(f'Shaded seat bearing {j}',x-.178,x+.178,55.922,56.313,29.523,29.555,2,.021)
 # Seat planks run continuously across the three bonded supports.
 for j in range(4):
  y=55.907+j*.098
  H=ring(15.178,17.369,y,y+.094,.033)
  I=ring(15.188,17.359,y+.008,y+.086,.028)
  loft(f'Continuous eased oak seating course {j+1}',[[(x,y,z) for x,y in A] for A,z in ((I,29.548),(H,29.565),(H,29.608),(I,29.621))],[3,4,3,4])
 slab('Continuous rounded oak front nose',15.194,17.353,55.890,55.922,29.548,29.612,3,.013,4)
 # Thin glazed back and stone kick rails replace protruding furniture at the passage margin.
 face('Limestone rear shield bedding',15.149,17.398,29.617,30.478,56.247,56.316,0,.034)
 face('Lower oak bolster rail',15.170,17.376,29.641,29.717,56.199,56.271,3,.025)
 face('Upper continuous dressed shellstone coping',15.127,17.417,30.439,30.494,56.218,56.319,1,.020)
 for k,x in enumerate((15.157,17.327)):
  face(f'Carved side border {k+1}',x,x+.066,29.700,30.447,56.227,56.306,1,.011)
 for row in range(4):
  z0=29.747+row*.167
  for j in range(14):
   x=15.224+j*.15
   face(f'Glazed field {row+1}.{j+1:02d}',x,x+.139,z0,z0+.150,56.221,56.254,5,.013)
   if (j+row)%2==0:
    x0=x+.07;zc=z0+.075;w=.039 if row in (1,2) else .030
    D=[(x0-w,zc),(x0,zc-.043),(x0+w,zc),(x0,zc+.043)]
    loft(f'Raised celadon lozenge {row+1}.{j+1:02d}',[[(u,y,z) for u,z in D] for y in (56.216,56.225)],[6,6])
 for x in (15.209,17.34):
  for z in (29.674,30.458):
   D=[(x+.014*cos(k*tau/16),z+.014*sin(k*tau/16)) for k in range(16)]
   loft(f'Bronze dowel cap {x:.3f} {z:.3f}',[[(u,y,z) for u,z in D] for y in (56.19 if z<30 else 56.21,56.225)],[7,7])
def qa():
 V=[o for o in S.objects if o.name.startswith(P)]
 assert len(V)==107,len(V)
 for ob in V:
  bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>5e-7,ob.name;bm.free()
 T=bvh(V,R)
 feet=bear=seating=corridor=doors=rail=0
 for x in (15.41,16.27,17.13):
  for dx in (-.065,0,.065):
   for y in (56.188,56.226,56.274):
    g=O((x+dx,y,29.019),(0,0,-1),.030)
    assert g and 'continuous floor' in g[1],g
    p=T((x+dx,y,28.976),(0,0,1),.04)
    assert p and 'floor-to-wall' in p[1],p;feet+=1
 for x in (15.20,15.45,15.78,16.13,16.57,16.93,17.13,17.34):
  for h in (29.727,29.901,30.096,30.275,30.431):
   o=O((x,56.162,h),(0,1,0),.19);p=T((x,56.166,h),(0,1,0),.16)
   assert o and 'crosshall wall pier' in o[1] and abs(o[0][1]-56.30)<.003,o
   assert p and 'bedding' in p[1] or p and ('glazed' in p[1].lower() or 'rail' in p[1] or 'lozenge' in p[1] or 'border' in p[1]),p
   bear+=1
 for j in range(4):
  y=55.947+j*.098+(.041 if j==3 else 0)
  for x in (15.23,15.45,15.72,16.11,16.43,16.71,17.02,17.30):
   p=T((x,y,29.70),(0,0,-1),.10);q=O((x,y,29.64),(0,0,-1),.66)
   assert p and abs(p[0][2]-29.621)<.003,(x,y,p)
   assert q and abs(q[0][2]-29)<.011,q;seating+=1
 for y in (54.25,54.41,54.58,54.81,55.01,55.21,55.43,55.61,55.78,55.875):
  for z in (29.06,29.22,29.46,29.65,29.86,30.05,30.34,30.62,30.92,31.14):
   assert not T((14.7,y,z),(1,0,0),3.01),(y,z);corridor+=1
 for x in (12.12,12.39,12.63,12.88,13.11,13.28,13.48,22.11,22.26,22.49,22.67):
  for z in (29.16,29.58,29.92,30.24,30.70,31.11):
   assert not T((x,54.06,z),(0,1,0),2.53),(x,z);doors+=1
 for x in (14.60,15.20,15.65,16.04,16.42,16.77,17.15,17.70,18.25):
  q=O((x,54.296,30.065),(0,-1,0),.24)
  assert q and q[1].startswith('S326 | Continuous'),q
  assert not T((x,54.58,30.065),(0,-1,0),.28)
  rail+=1
 return dict(stage='S448',closed_ashlar_oak_glaze_parts=len(V),existing_floor_bearings=feet,existing_wall_bearings=bear,seat_surface_samples=seating,unobstructed_corridor_samples=corridor,unchanged_door_approaches=doors,original_easy_grip_rail_samples=rail,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
w=qa();assert w['old_mesh_digest']==d
if not verify:
 S['S448 domestic crosshall pause seat']='Wall-keyed two-place oak pause bench with stone shoes and a shallow glazed back fitted along north crosshall between private doors, preserving opposite continuous rail and the central route.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(w,indent=2)+'\n')
