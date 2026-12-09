import bpy,math,bmesh,sys,json,hashlib
from mathutils import Vector
from pathlib import Path
sc=bpy.context.scene; out=Path(sys.argv[sys.argv.index('--')+1])
assert len(sc.objects)==12820
prefix='S269 | '
def fp():
 return hashlib.sha256(repr(sorted((o.name,tuple(tuple(r) for r in o.matrix_world),o.data.name if o.data else None) for o in sc.objects if not o.name.startswith(prefix))).encode()).hexdigest()
baseline=fp()
def ray(p,d=(1,0,0),dmax=1.15):
 h,z,n,i,o,_=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(p),Vector(d),distance=dmax)
 return (o.name,tuple(round(x,5) for x in z)) if h else None
ap=[(6.76,35.55+i*.082,29.16+.19*j) for i in range(17) for j in range(11)]
floor=[(7.31+(i*.056),35.57+j*.088,29.13) for i in range(8) for j in range(16)]
base=[ray(p) for p in ap]; land=[ray(p,(0,0,-1),.20) for p in floor]
for y in (35.45,37.02):
 h=ray((7.33,y,29.16),(0,0,-1),.32); assert h and abs(h[1][2]-29)<.10,h
c=bpy.data.collections.new('S269 | Receiving arch stone jambs and cart guards');sc.collection.children.link(c)
def mat(n,rgb,metal=0):
 m=bpy.data.materials.new(prefix+n);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.63;p.inputs['Metallic'].default_value=metal;return m
stones=[mat('Dressed limestone '+str(i),rgb) for i,rgb in enumerate([(.55,.44,.33),(.59,.48,.37),(.63,.52,.41)])]
green=mat('Sea-green bake',(.054,.235,.247)); bronze=mat('Rubbed bronze',(.37,.213,.082),.61)
def slab(n,xy,z0,z1,m,b=.006):
 N=len(xy);vs=[(x,y,z) for z in (z0,z1) for x,y in xy];fs=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 me=bpy.data.meshes.new(prefix+n);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert bm.calc_volume()>0 and all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(prefix+n,me);c.objects.link(o);me.materials.append(m)
 x=o.modifiers.new('Dressed edges','BEVEL');x.width=b;x.segments=3;o.modifiers.new('Preserve slab normals','WEIGHTED_NORMAL')
 return o
for side,y in [('South',35.446),('North',37.027)]:
 R=[]
 for k,(z0,z1,width,depth) in enumerate([(29.,29.16,.147,.113),(29.16,29.49,.145,.123),(29.49,29.87,.143,.117),(29.87,30.24,.140,.102),(30.24,30.71,.138,.099),(30.71,31.10,.134,.103),(31.10,31.267,.148,.100)]):
  x0=7.264;x1=x0+depth;L=y-width/2;H=y+width/2
  xy=[(x0,L),(x1-.018,L),(x1,L+.017),(x1,H-.017),(x1-.018,H),(x0,H)]
  slab(f'{side} fitted ashlar course {k}',xy,z0,z1,stones[(k+1)%3],.005)
 for k,z in enumerate((29.247,29.61,29.962)):
  x0=7.366 if k<2 else 7.354; x1=x0+.036
  S=.058
  slab(f'{side} replaceable bumper {k}',[(x0,y-S),(x1-.013,y-S),(x1,y-S+.014),(x1,y+S-.014),(x1-.013,y+S),(x0,y+S)],z,z+.080,bronze,.007)
 slab(f'{side} glazed spring link',[(7.354,y-.052),(7.372,y-.052),(7.372,y+.052),(7.354,y+.052)],31.158,31.248,green,.004)
bpy.context.view_layer.update()
assert fp()==baseline and len(c.objects)==22
assert [ray(p) for p in ap]==base and [ray(p,(0,0,-1),.20) for p in floor]==land
bearing=[ray((7.55,y,z),(-1,0,0),.24) for y in (35.446,37.027) for z in (29.29,29.65,30.0)]
assert all(h and 'replaceable bumper' in h[0] for h in bearing),bearing
c['purpose']='Wall-side jamb cladding and wear blocks below the existing arch; stays outside the entrance opening.'
qa=dict(stage='S269',original_objects_unchanged=12820,new_closed_meshes=len(c.objects),unchanged_aperture_probes=len(ap),unchanged_floor_probes=len(floor),strike_face_probes=len(bearing),unobstructed_design_width_m=1.41)
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
