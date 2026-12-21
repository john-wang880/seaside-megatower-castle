"""S525 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S525 | '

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
R=((40.14,44.66),(51.23,58.30),(39.65,48.80))
base=[o for o in S.objects if not o.name.startswith(P)]
def sel(s):return [o for o in base if o.name.startswith(s)]
floors=[bvh(sel(f'S91 | flight {k} monolithic'),R) for k in (1,2)]
turn=bvh(sel('S91 | turn landing'),R)
ceils=bvh([o for o in sel('S91 |') if 'ceiling' in o.name],R)
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);verify='verify' in args
def z_at(h,x,y):
 p=h((x,y,47.45),(0,0,-1),8)
 assert p,(x,y)
 return p[0][2]
pal=[('Blue-gray slate',(.22,.32,.35)),('Midwinter slate',(.26,.36,.388)),('Sea green graphite',(.21,.307,.30)),('Ivory shellstone nosing',(.69,.61,.47)),('Dark split-slate bedding',(.174,.229,.247)),('Salt-worn blue slate',(.292,.388,.41)),('Pale shell-gray trimming',(.51,.50,.44))]
def specs():
 for f,x0 in enumerate((40.4,42.6)):
  for i in range(18):
   a=53.06+i*.28;b=a+.28;d=1 if f==0 else -1
   z=z_at(floors[f],x0+.9,(a+b)*.5)
   # Each finish course has a thin continuous bed underlying a full-width colored riser-reading nose.
   a+=.005;b-=.005
   nx=[x0+.035,x0+.19,x0+1.61,x0+1.765]
   for j in range(3):
    x=nx[j];X=nx[j+1]
    s0,s1=(a,b-.036) if d==1 else (a+.036,b)
    yield f'Flight {f+1} tread {i+1:02d} field {j+1}',(x+.002,X-.002,s0,s1),z,.014,(4 if j!=1 else (0,1,2,5,0,1)[(i+2*f)%6])
   yield f'Flight {f+1} shellstone leading edge {i+1:02d}',(nx[0],nx[-1],b-.036,b+.007) if d==1 else (nx[0],nx[-1],a-.007,a+.036),z,.014,(3 if i%6!=0 else 6)
 xy=[40.435,40.59,41.325,42.06,42.8,43.535,44.21,44.365]
 yy=[51.492,51.62,52.075,52.53,52.905,53.035]
 z=z_at(turn,41,52)
 for j,(y,Y) in enumerate(zip(yy,yy[1:])):
  for i,(x,X) in enumerate(zip(xy,xy[1:])):
   margin=(i in (0,6) or j in (0,4))
   color=(3 if j==4 else 6) if margin else ((2 if j==2 else (0,5,1,0,2)[(i+2*j)%5]))
   yield f'Turn landing fitted slate {j+1}-{i+1}',(x+.002,X-.002,y+.002,Y-.002),z,.012,color
def make():
 C=bpy.data.collections.new(P+'Salt-slate stair dressing');S.collection.children.link(C)
 M=[]
 for name,c in pal:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*c,1);m.use_nodes=True
  s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.87
  M.append(m)
 for name,(x,X,y,Y),z,h,col in specs():
  V=[]
  for u,zz in [(0,z-.028),(0,z+h-.003),(.002,z+h)]:
   V += [(x+u,y+u,zz),(X-u,y+u,zz),(X-u,Y-u,zz),(x+u,Y-u,zz)]
  F=[(3,2,1,0)]+[(k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i) for k in [0,4] for i in range(4)]+[(8,9,10,11)]
  m=bpy.data.meshes.new(P+name);m.from_pydata(V,[],F);m.update();m.materials.append(M[col]);m.materials.append(M[4])
  for p in m.polygons[1:5]:p.material_index=1
  o=bpy.data.objects.new(P+name,m);C.objects.link(o)
def qa():
 spec=list(specs());obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==len(spec)==179
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
 H=bvh(obs,R);bear=0;up=0;gap=0;heights=[[],[]];min_ceiling=10
 for name,(x,X,y,Y),z,h,col in spec:
  o=S.objects[P+name]
  assert all(z-.0281<=v.co.z<=z+.0141 for v in o.data.vertices)
  Z=turn if name.startswith('Turn') else floors[int(name[7])-1]
  for i in (.15,.37,.63,.85):
   for j in (.23,.47,.76):
    a=x+i*(X-x);b=y+j*(Y-y);g=z_at(Z,a,b)
    assert abs(g-z)<.0002,(name,a,b,z,g)
    s=H((a,b,z+.055),(0,0,-1),.075)
    assert s and s[1]==o.name and abs(s[0][2]-z-h)<.0002,(name,s)
    bear+=1
    c=ceils((a,b,z+h+.022),(0,0,1),4)
    if c:
     min_ceiling=min(min_ceiling,c[0][2]-z-h)
     assert c[0][2]-z-h>2.48,(name,c)
     up+=1
 for f,x0 in enumerate((40.4,42.6)):
  for i in range(18):
   y=53.06+(i+.5)*.28;x=x0+.9
   z=z_at(floors[f],x,y)
   s=H((x,y,z+.06),(0,0,-1),.07);assert s
   heights[f].append(s[0][2])
  rises=[abs(a-b) for a,b in zip(heights[f],heights[f][1:])]
  assert .14<min(rises) and max(rises)<.178,rises
 for i in range(32):
  x=40.66+i*.112
  for j in range(18):
   z=42.939+j*.11
   assert not H((x,51.75,z),(0,1,0),1.16)
   gap+=1
 return dict(stage='S525',closed_meshes=len(obs),flight_count=2,treads=36,turn_landing_pavers=35,max_finish_raise_m=.014,bedded_cap_samples=bear,head_clearance_samples=up,min_sampled_headroom_m=round(min_ceiling,4),landing_crossing_samples=gap,old_mesh_digest=digest())
d=digest()
if not verify:make();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S525 Tower stair stonework']='Two continuously dressed stair flights with pale leading edges and a bedded slate turn landing; S91 stair structure, handrails, ceiling and adjoining levels retained. Static model.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
