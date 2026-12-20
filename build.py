"""S515 east receiving open sorting bays."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S515 | '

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
R=((30.15,31.83),(47.16,48.77),(29.9,31.47))
old=[o for o in S.objects if not o.name.startswith(P)]
wall=bvh([o for o in old if o.name=='S89 | east domestic interior lining'],R)
counter=bvh([o for o in old if o.name=='S261 | single honed stone counter'],R)
def build():
 C=bpy.data.collections.new(P+'East receiving wall | two open sorting bays');S.collection.children.link(C)
 M=[]
 for n,c,r in [('Salt-aged chestnut',(.284,.179,.100),.68),('Honey cut edge',(.445,.305,.160),.65),('Oiled dark oak',(.203,.126,.073),.74),('Dull cast bronze',(.437,.323,.183),.44),('Green faience',(.166,.329,.298),.40),('Cream shell-lime',(.609,.533,.410),.82),('Muted green faience',(.208,.380,.342),.47)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
  if 'bronze' in n:p.inputs['Metallic'].default_value=.53
  M.append(m)
 def prism(n,A,f,g,j,k=None,axis='y'):
  N=len(A)
  def pt(u,v,q):return (u,q,v) if axis=='y' else (q,u,v) if axis=='x' else (u,v,q)
  V=[pt(u,v,q) for q in (f,g) for u,v in A]
  F=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
  name=P+n;me=bpy.data.meshes.new(name);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p in me.polygons:p.material_index=j if p.index<2 or k is None else k
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
  C.objects.link(bpy.data.objects.new(name,me))
 def box(n,x0,x1,y0,y1,z0,z1,j,k=None,r=.012):
  d=min(r,(x1-x0)/3,(y1-y0)/3)
  A=[(x0+d,y0),(x1-d,y0),(x1,y0+d),(x1,y1-d),(x1-d,y1),(x0+d,y1),(x0,y1-d),(x0,y0+d)]
  prism(n,A,z0,z1,j,k,'z')
 lo,hi=47.253,48.702
 box('Ashlar belt set into east wall',31.707,31.774,lo,hi,30.798,30.911,5,5)
 for i,y in enumerate((47.32,47.978,48.636)):
  box(f'Wall socket backing {i}',31.698,31.775,y-.044,y+.044,30.751,31.407,2,1)
  A=[(31.25,30.885),(31.33,30.913),(31.743,30.914),(31.762,30.891),(31.757,30.752),(31.692,30.750),(31.653,30.771),(31.618,30.800),(31.528,30.825),(31.378,30.835),(31.280,30.845)]
  prism(f'Shaped underside corbel {i}',A,y-.038,y+.038,0,1)
  box(f'Tall back frame dividing bay {i}',31.662,31.705,y-.040,y+.040,30.896,31.416,0,1)
  for z in (30.788,31.335):
   A=[(y+.017*cos(j*pi/5),z+.017*sin(j*pi/5)) for j in range(10)]
   prism(f'Bronze pin {i} at {z}',A,31.653,31.684,3,None,'x')
 box('Continuous front lip of working shelf',31.198,31.269,lo,hi,30.871,30.970,0,1)
 box('Continuous rear leathered stop',31.660,31.752,lo,hi,30.886,30.977,2,1)
 for i,(a,b) in enumerate(((47.363,47.935),(48.021,48.591))):
  # Two fitted surfaces alternate boards and narrow open draining seams.
  for j in range(9):
   y=a+(b-a)/9*j+.004
   box(f'Air-gapped sorting plank {i}-{j}',31.253,31.683,y,y+(b-a)/9-.008,30.898,30.941,0 if j%4 else 1,2,.007)
  for j in range(5):
   y=a+(b-a)/5*j+.012
   box(f'Glazed splash panel {i}-{j}',31.697,31.722,y,y+(b-a)/5-.012,30.981,31.275,4 if (j+i)%2 else 6,4,.007)
  x=31.691;y=(a+b)/2
  # The bay mark is flush with the back and remains off the working surface.
  if i==0:
   A=[(y-.072,31.135),(y,31.067),(y+.072,31.135),(y,31.203)]
  else:
   A=[(y-.084,31.104),(y-.050,31.094),(y,31.107),(y+.050,31.12),(y+.084,31.11),(y+.084,31.146),(y+.050,31.156),(y,31.142),(y-.050,31.129),(y-.084,31.139)]
  prism(f'Local enamel bay mark {i}',A,x,x+.010,5,None,'x')
  for z in (30.963,31.280):
   box(f'Horizontal backing rail {i} at {z}',31.688,31.751,a,b,z,z+.018,2,1,.008)
 for i,y in enumerate((47.319,47.979,48.637)):
  box(f'Raised lateral shelf stop {i}',31.243,31.684,y-.026,y+.026,30.927,31.001,0,1)
  A=[(31.29,31.375),(31.32,31.414),(31.751,31.432),(31.765,31.413),(31.754,31.264),(31.712,31.260),(31.658,31.298),(31.608,31.327),(31.495,31.343),(31.322,31.353)]
  prism(f'Light shaped hood bracket {i}',A,y-.031,y+.031,0,1)
 box('Lift-off style dust shelf under hood',31.223,31.761,lo-.018,hi+.018,31.373,31.440,0,1)
 box('Bronze bead facing work lane',31.209,31.252,lo+.018,hi-.018,31.384,31.409,3,1,.010)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==60,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in b.edges) and b.calc_volume(signed=True)>1e-9,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co
   assert 31.19<x<31.783 and 47.22<y<48.733 and 30.742<z<31.449,(o.name,tuple(v.co))
 h=bvh(obs,R);seats=0;slots=0;clear=0
 for y in (47.32,47.978,48.636):
  for z in (30.771,30.884,31.020,31.192,31.363):
   a=wall((31.17,y,z),(1,0,0),.64); b=h((31.17,y,z),(1,0,0),.64)
   assert a and b and b[0][0]<a[0][0]<31.761,(y,z,a,b)
   seats+=1
 for i,(a,b) in enumerate(((47.363,47.935),(48.021,48.591))):
  for j in range(9):
   y=a+(b-a)/9*(j+.5)
   for x in (31.30,31.40,31.49,31.58):
    k=h((x,y,31.15),(0,0,-1),.29);assert k and 'sorting plank' in k[1] and abs(k[0][2]-30.941)<.001,(x,y,k);slots+=1
 for j in range(31):
  y=47.246+.047*j
  for i in range(18):
   x=30.535+i*.055
   k=counter((x,y,30.62),(0,0,-1),.80);assert k and abs(k[0][2]-30.03)<.003,(x,y,k)
   assert not h((x,y,30.55),(0,0,1),.179),(x,y)
   clear+=1
 for j in range(32):
  y=47.25+j*.046
  for i in range(9):
   z=30.180+i*.11
   assert not h((30.33,y,z),(1,0,0),.85),(y,z);clear+=1
 return dict(stage='S515',two_open_sorting_bays=2,closed_meshes=len(obs),wall_seats=seats,sorting_surface_checks=slots,clear_counter_and_work_aisle_probes=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S515 East receiving sorting bays']='Two wall-seated, open sorting bays above the stone receiving counter, distinct from the adjacent upright dish-drying rack. The counter, lower crock cradle and aisles are preserved.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
