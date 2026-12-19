"""S479 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S479 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((28.86,31.34),(42.13,43.49),(29.79,31.26))
old=[o for o in S.objects if not o.name.startswith(P)]
def build():
 C=bpy.data.collections.new(P+'Wash bay | folded linen and bronze peg rail');S.collection.children.link(C)
 palette=[('Lime bedding',(.418,.361,.283),.82,0),('Honey oak',(.285,.130,.052),.64,0),('Chased bronze',(.58,.33,.11),.38,.56),('Dark blue faience',(.079,.243,.284),.39,0),('Oyster clay',(.62,.55,.39),.6,0),('Undyed flax linen',(.68,.53,.33),.9,0),('Indigo woven border',(.098,.208,.285),.94,0),('Ochre woven selvedge',(.66,.386,.156),.91,0)]
 M=[]
 for n,c,r,m in palette:
  a=bpy.data.materials.new(P+n);a.diffuse_color=(*c,1);a.use_nodes=True;s=a.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=r;s.inputs['Metallic'].default_value=m;M.append(a)
 def obj(n,v,f,inds):
  n=P+n;me=bpy.data.meshes.new(n);me.from_pydata(v,[],f)
  for m in M:me.materials.append(m)
  for p,i in zip(me.polygons,inds):p.material_index=i
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(n,me);C.objects.link(ob)
 def prism(n,xz,y0,y1,m):
  N=len(xz);v=[(x,y,z) for y in (y0,y1) for x,z in xz];f=[tuple(range(N)),tuple(reversed(range(N,2*N)))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)];obj(n,v,f,[m]*len(f))
 def cham(x,X,z,Z,d):
  return [(x+d,z),(X-d,z),(X,z+d),(X,Z-d),(X-d,Z),(x+d,Z),(x,Z-d),(x,z+d)]
 def sweep(n,pts,rs,m,N=16):
  v=[];f=[]
  for i,(p,r) in enumerate(zip(pts,rs)):
   p=Vector(p);t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
   ref=Vector((0,0,1)) if abs(t.z)<.8 else Vector((1,0,0));a=t.cross(ref).normalized();b=t.cross(a)
   v.extend(tuple(p+r*(a*cos(j*2*pi/N)+b*sin(j*2*pi/N))) for j in range(N))
  f=[tuple(range(N-1,-1,-1))]
  for i in range(len(pts)-1):
   f.extend((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for j in range(N))
  f.append(tuple((len(pts)-1)*N+j for j in range(N)))
  obj(n,v,f,[m]*len(f))
 prism('Wall keyed lime bed',cham(30.565,31.128,30.665,31.046,.028),42.195,42.240,0)
 prism('Chamfered blue faience washback',cham(30.572,31.121,30.679,31.035,.031),42.235,42.258,3)
 for i in range(8):
  x=30.613+i*.0664
  for j,z in enumerate((30.715,31.002)):
   prism(f'Inlaid crest {i} {j}',[(x-.017,z),(x,z-.012),(x+.017,z),(x,z+.012)],42.257,42.263,4)
 prism('Oak hanging rail',cham(30.578,31.114,30.892,30.968,.016),42.252,42.313,1)
 for i,x in enumerate((30.619,31.074)):
  sweep(f'Pinned bronze stanchion {i}',[(x,42.301,30.924),(x,42.38,30.924),(x,42.448,30.936)],[.031,.024,.021],2)
  sweep(f'Cold-headed bronze pin {i}',[(x,42.447,30.936),(x,42.464,30.936)],[.027,.024],2)
 sweep('Rounded horizontal towel bar',[(30.6,42.448,30.936),(30.613,42.448,30.936),(31.081,42.448,30.936),(31.094,42.448,30.936)],[.011,.017,.017,.011],2)
 # Cross-section of one continuous folded textile; both layers are physically distinct.
 curve=[(42.400,30.727),(42.405,30.780),(42.411,30.84),(42.416,30.89),(42.427,30.922)]
 curve += [(42.448+.0178*cos(pi-i*pi/12),30.936+.0178*sin(pi-i*pi/12)) for i in range(13)]
 curve += [(42.472,30.907),(42.485,30.875),(42.491,30.828),(42.497,30.808),(42.498,30.794),(42.501,30.777),(42.505,30.765),(42.508,30.746),(42.511,30.730),(42.513,30.707),(42.515,30.684),(42.518,30.668),(42.521,30.652)]
 W=28;L=len(curve);v=[];F=[];mi=[]
 for side in (0,1):
  for i,(y,z) in enumerate(curve):
   damp=min(1,max(0,abs(i-11)-6)/7)
   prev=curve[max(0,i-1)];nxt=curve[min(L-1,i+1)];dy=nxt[0]-prev[0];dz=nxt[1]-prev[1];scale=math.hypot(dy,dz);u=(side-.5)*.003
   for j in range(W+1):
    t=j/W; x=30.694+t*.307+.004*sin(i*.49+t*.8)
    v.append((x,y+u*dz/scale+damp*(.008*sin(t*6*pi+.013*i)+.003*sin(t*13*pi)),z-u*dy/scale+damp*.005*cos(t*5*pi+.6)))
 N=(W+1)*L
 for s in (0,1):
  for i in range(L-1):
   for j in range(W):
    k=s*N+i*(W+1)+j;F.append((k,k+1,k+W+2,k+W+1))
    mi.append(7 if j in (1,W-2) or i in (L-4,L-8) else (6 if i in (L-7,L-6,L-5) else 5))
 for i in range(L-1):
  for j in (0,W):
   k=i*(W+1)+j;F.append((k,k+W+1,k+W+1+N,k+N));mi.append(7)
 for i in (0,L-1):
  for j in range(W):
   k=i*(W+1)+j;F.append((k,k+1,k+1+N,k+N));mi.append(7)
 obj('Folded flax towel with woven indigo band and hand finished selvedges',v,F,mi)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==25,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>1e-10,o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 30.56<x<31.13 and 42.19<y<42.54 and 30.64<z<31.05,(o.name,tuple(v.co))
 H=bvh([o for o in old if o.name.startswith('S101 | bonded rear wall core 2') or o.name.startswith('S101 | staggered dressed')],R)
 G=bvh(obs,R); fixing=clear=0
 textile=bvh([o for o in obs if "Folded flax" in o.name],R)
 bar=bvh([o for o in obs if "Rounded horizontal" in o.name],R)
 bearing=0
 for i in range(23):
  x=30.714+i*.012
  a=textile((x,42.448,30.936),(0,0,1),.04);b=bar((x,42.448,30.936),(0,0,1),.04)
  assert a and b and abs(a[0][2]-b[0][2])<.003,(a,b);bearing+=1
 for i in range(18):
  for j in range(12):
   x=30.605+i*.028;z=30.699+j*.027
   h=H((x,42.31,z),(0,-1,0),.19);g=G((x,42.17,z),(0,1,0),.20)
   assert h and g and g[0][1]<h[0][1],(h,g);fixing+=1
 for i in range(44):
  x=28.925+i*.052
  for j in range(15):
   z=29.83+j*.055
   assert not G((x,43.36,z),(0,-1,0),.775);clear+=1
 return dict(stage='S479',closed_meshes=len(obs),cloth_bearing_probes=bearing,ashlar_seating_probes=fixing,retained_front_access_probes=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S479 Wash bay linen rail']='Indigo-striped flax folds over a pinned bronze rail at the east end of the built-in basin; splashback glaze protects the ashlar without narrowing the washing apron.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
