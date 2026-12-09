import bpy,sys,json,bmesh
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]); scene=bpy.context.scene
shelfbase=bpy.data.objects['S89 | family bookcase carcass']
stroke='S263 | '
def fingerprint():
 return {o.name:(tuple(round(a,7) for row in o.matrix_world for a in row),o.data.name if o.data else '') for o in scene.objects if not o.name.startswith(stroke)}
def snap(x,y,z=30.15,dist=1.25):
 hit,p,_,_,o,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector((0,0,-1)),distance=dist)
 return (o.name,round(p.z,4)) if hit else None
old=fingerprint()
area=[(9.6+i*.19,42.86+j*.075) for i in range(16) for j in range(6)]
passage=[(9.1+i*.22,43.38+j*.17) for i in range(17) for j in range(11)]
old_a=[snap(*v) for v in area]; old_p=[snap(*v) for v in passage]
assert all(x and 28.99<=x[1]<=29.02 for x in old_a)
assert all(x and 28.99<=x[1]<=29.02 for x in old_p)
col=bpy.data.collections.new('S263 | North-facing family archive');scene.collection.children.link(col)
def material(n,c):
 m=bpy.data.materials.new(stroke+n);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.43;return m
oak=material('oiled tide oak',(.24,.106,.041));lime=material('salt limestone',(.53,.47,.36));glaze=material('blue-green ceramic',(.04,.27,.26));bronze=material('warm bronze',(.49,.28,.091));indigo=material('indigo depth',(.045,.119,.15))
made=[]
def piece(n,x0,x1,y0,y1,z0,z1,m,ch=.012):
 pts=[(x0+ch,y0),(x1-ch,y0),(x1,y0+ch),(x1,y1-ch),(x1-ch,y1),(x0+ch,y1),(x0,y1-ch),(x0,y0+ch)]
 verts=[(x,y,z) for z in (z0,z1) for x,y in pts]
 faces=[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
 me=bpy.data.meshes.new(stroke+n);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 o=bpy.data.objects.new(stroke+n,me);col.objects.link(o);o.data.materials.append(m);made.append(o);return o
piece('floor-fitted continuous stone plinth',9.50,12.50,42.822,43.278,29.006,29.148,lime,.037)
for i,(lo,hi) in enumerate([(9.51,9.642),(10.96,11.045),(12.36,12.49)]):
 piece('oak upright '+str(i),lo,hi,42.825,43.247,29.147,31.067,oak)
 piece('glazed crown collar '+str(i),lo-.007,hi+.007,43.205,43.252,30.998,31.042,glaze,.008)
for i,z in enumerate((29.16,29.625,30.075,30.535,31.035)):
 for j,(lo,hi) in enumerate([(9.631,10.968),(11.036,12.372)]):
  piece(f'open deep shelf {i}-{j}',lo,hi,42.835,43.227,z,z+.062,oak,.015)
  piece(f'rounded bronze shelf edge {i}-{j}',lo+.024,hi-.024,43.215,43.241,z+.034,z+.060,bronze,.007)
piece('continuous carved oak cornice',9.493,12.506,42.815,43.273,31.078,31.166,oak,.025)
piece('indigo cornice reveal',9.541,12.458,43.260,43.279,31.105,31.133,indigo,.007)
for i in range(18):
 x=9.58+i*.162
 piece('glazed crown tile '+str(i),x,x+.10,43.263,43.284,31.106,31.137,glaze,.008)
bpy.context.view_layer.update()
assert fingerprint()==old
assert [snap(*v) for v in passage]==old_p
levels=(29.16,29.625,30.075,30.535)
tests=0
for i,z in enumerate(levels):
 for j,(a,b) in enumerate(((9.73,10.88),(11.12,12.28))):
  for k in range(8):
   x=a+(b-a)*k/7
   for y in (42.901,43.024,43.178):
    h=snap(x,y,z+.28,.28);assert h and h[0].startswith(stroke+f'open deep shelf {i}-{j}') and abs(h[1]-(z+.062))<.001
    tests+=1
    h,*_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,43.39,z+.21)),Vector((0,-1,0)),distance=.46)
    assert not h
scene['S263 verified shelves']=8; scene['S263 unchanged approach probes']=len(passage)
scene['S263 scope']='Room-facing family archive shelving; static furniture geometry; no scripts or access logic required.'
(P/'qa.json').write_text(json.dumps(dict(stage='S263',mesh_count=len(made),usable_open_bays=8,previous_scene_objects_unchanged=len(old),unchanged_approach_samples=len(passage),shelf_surface_and_entry_samples_each=tests,footprint_floor_samples=len(area),depth_m=.39,width_m=3.013,external_silhouette_changed=False),indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'candidate.blend'),compress=True)
