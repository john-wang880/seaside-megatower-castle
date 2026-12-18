"""S451 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S451 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((30.8,31.79),(51.47,53.16),(29.84,31.24))
old=[o for o in S.objects if not o.name.startswith(P)]
def build():
 C=bpy.data.collections.new(P+'Refectorium hot-tray draining rack');S.collection.children.link(C)
 palette=[('Dark quarter-sawn oak',(.238,.126,.054)),('Oiled grain edge',(.445,.270,.118)),('Verdigris bronze',(.156,.293,.252)),('Warm copper rim',(.625,.305,.131)),('Brushed copper tray',(.348,.174,.094))]
 M=[]
 for name,col in palette:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*col,1);m.use_nodes=True
  n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1);n.inputs['Roughness'].default_value=.44;n.inputs['Metallic'].default_value=.44 if len(M)>=2 else 0
  M.append(m)
 def ring(a,b,c,d,e):return [(a+e,c),(b-e,c),(b,c+e),(b,d-e),(b-e,d),(a+e,d),(a,d-e),(a,c+e)]
 def loft(n,T,k):
  L=len(T[0]);V=sum(T,[]);F=[tuple(range(L))]
  for j in range(len(T)-1):
   for i in range(L):
    a=j*L+i;b=j*L+(i+1)%L;F.append((a,b,b+L,a+L))
  F.append(tuple(range(len(V)-L,len(V))))
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update();me.materials.append(M[k])
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(P+n,me);C.objects.link(ob)
 def slab(n,a,b,c,d,z,Z,k,e=.012):
  T=ring(a,b,c,d,e);loft(n,[[(x,y,q) for x,y in T] for q in (z,Z)],k)
 for j,x in enumerate((31.485,31.645)):
  slab(f'Notched longitudinal oak bearing {j+1}',x-.028,x+.028,51.747,52.891,30.472,30.529,0,.015)
  slab(f'Copper wear facing {j+1}',x-.019,x+.019,51.770,52.867,30.522,30.532,3,.008)
 for y in (51.763,52.875):slab(f'Transverse oak tie {y}',31.455,31.676,y-.017,y+.017,30.473,30.533,1,.01)
 for j in range(7):
  y=51.782+j*.179
  L=[(.456,.535),(.456,.630),(.482,.715),(.525,.761),(.577,.784),(.632,.768),(.669,.721),(.674,.534)]
  # U-shaped stave, with a real open middle between the front and rear supports.
  T=[(31+x,30+z) for x,z in L]+[(31+x,30+z) for x,z in [( .650,.534),(.645,.714),(.619,.743),(.576,.757),(.537,.738),(.505,.704),(.483,.626),(.483,.535),(.481,.522),(.457,.522)]]
  loft(f'Raised U divider {j+1}',[[(x,Y,z) for x,z in T] for Y in (y-.016,y+.016)],2)
 for j in (1,4):
  y=51.782+j*.179+.0895
  shift=.016 if j==1 else 0
  # The face has a beveled turned-in rim and recessed center rather than a flat rectangle.
  rings=[ring(31.468,31.674,30.532,30.907+shift,.033),ring(31.468,31.674,30.532,30.907+shift,.033),ring(31.481,31.660,30.553,30.892+shift,.030),ring(31.494,31.648,30.563,30.882+shift,.029)]
  loft(f'Copper kitchen tray {j+1}',[[(x,Y+(z-30.54)*.095,z) for x,z in T] for Y,T in zip((y-.023,y-.004,y+.004,y-.007),rings)],3)
  T=ring(31.500,31.643,30.570,30.872+shift,.027)
  loft(f'Recessed tray insert {j+1}',[[(x,Y+(z-30.54)*.095,z) for x,z in T] for Y in (y-.008,y-.005)],4)
def qa():
 O=bvh(old,R)
 V=[o for o in S.objects if o.name.startswith(P)];T=bvh(V,R)
 assert len(V)==17,len(V)
 for ob in V:
  bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>5e-7,ob.name;bm.free()
 bearings=aisle=worktop=dividers=0
 for y in (51.78,51.96,52.14,52.32,52.50,52.68,52.85):
  for x in (31.485,31.645):
   q=O((x,y,30.482),(0,0,-1),.025);assert q and 'Deep upper plate shelf' in q[1],q
   q=T((x,y,30.46),(0,0,1),.020);assert q and 'oak bearing' in q[1],q;bearings+=1
 for y in (51.61,51.79,52.00,52.20,52.40,52.60,52.80,53.0):
  for z in (29.91,30.05,30.28,30.501,30.66,30.80,31.02):
   assert not T((30.82,y,z),(1,0,0),.57);aisle+=1
  for x in (31.43,31.52,31.61):
   q=O((x,y,30.085),(0,0,-1),.17);assert q and 'dry staging slab' in q[1],q
   assert not T((x,y,30.170),(0,0,-1),.21);worktop+=1
 for j in range(7):
  y=51.782+j*.179
  for x,z in ((31.468,30.611),(31.661,30.595)):
   q=T((x,y-.025,z),(0,1,0),.05);assert q and 'Raised U divider' in q[1],q;dividers+=1
 return dict(stage='S451',closed_rack_and_tray_parts=len(V),shelf_bearings=bearings,clear_front_samples=aisle,unchanged_lower_work_surface=worktop,divider_samples=dividers,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S451 hot tray rest']='Refectory dry upper shelf receives wall-side oak and bronze dividers separating six upright tray bays, above the unchanged serving surface.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
