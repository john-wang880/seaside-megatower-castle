import bpy,sys,json,bmesh
from pathlib import Path
from mathutils import Vector,Matrix
p=Path(sys.argv[sys.argv.index('--')+1])
s=bpy.context.scene
base_count=len(bpy.data.objects)
assert base_count==13938
sections=[38.59+j*.048 for j in range(69)]
def corridor():
 d=bpy.context.evaluated_depsgraph_get()
 return [s.ray_cast(d,Vector((21.34,y,29.06+k*.11)),Vector((1,0,0)),distance=.92)[0] for y in sections for k in range(20)]
old=corridor()
c=bpy.data.collections.new('S303 | Lit service passage ceiling');s.collection.children.link(c)
def mat(name,rgb,metal=0,emit=0):
 m=bpy.data.materials.new('S303 | '+name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*rgb,1);n.inputs['Metallic'].default_value=metal
 n.inputs['Emission Color'].default_value=(*rgb,1);n.inputs['Emission Strength'].default_value=emit
 return m
iv=mat('Pale salt limestone',(.55,.47,.34)); sl=mat('Blue grey timber',(.115,.207,.222))
br=mat('Dark patinated bronze',(.39,.24,.09),.68);warm=mat('Amber hidden light recess',(.98,.61,.24),0,2)
def block(name,xyz,size,m,b=.008):
 label='S303 | '+name
 mesh=bpy.data.meshes.new(label)
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((*size,1.0)));bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new(label,mesh);c.objects.link(o);o.location=xyz;mesh.materials.append(m)
 if b:
  mod=o.modifiers.new('Dressed visible arris','BEVEL');mod.width=b;mod.segments=3
  o.modifiers.new('Lighting normals','WEIGHTED_NORMAL')
 return o
for side,x,sign in [('west',21.10,1),('east',22.50,-1)]:
 for i in range(8):
  y=38.69+i*.42
  block(f'{side} masonry cove {i+1}',(x+sign*.051,y,31.35),(.12,.417,.16),iv)
  block(f'{side} bronze shadow lip {i+1}',(x+sign*.106,y,31.291),(.025,.416,.025),br,.003)
  block(f'{side} amber inset {i+1}',(x+sign*.108,y,31.319),(.018,.385,.019),warm,.002)
 for i,y in enumerate([38.83,39.63,40.76,41.51]):
  d=bpy.data.lights.new(f'S303 | {side} cove pool {i+1}','POINT')
  d.color=(1,.73,.4);d.energy=7;d.shadow_soft_size=.18
  o=bpy.data.objects.new(d.name,d);c.objects.link(o);o.location=(x+sign*.168,y,31.24)
for i,y in enumerate([38.79,39.19,39.59,39.93,40.54,40.94,41.34,41.74]):
 block(f'Ceiling transverse timber {i+1}',(21.8,y,31.465),(1.23,.13,.105),sl,.014)
 for side,x in [('west',21.21),('east',22.39)]:
  block(f'{side} transverse timber seat {i+1}',(x,y,31.426),(.21,.17,.105),iv,.012)
bpy.context.view_layer.update()
new=corridor()
assert old==new
assert sum(not x for x in new)>1250
meshes=[o for o in c.objects if o.type=='MESH']
minz=min((o.matrix_world@Vector(v)).z for o in meshes for v in o.bound_box)
assert minz>31.26
for o in meshes:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
assert len(bpy.data.objects)==base_count+len(c.objects)
s['S303 scope']='Pantry service passage: timber crosspieces, wall-borne limestone coves and eight lamps; existing route preserved. Static Blender scene.'
bpy.ops.wm.save_as_mainfile(filepath=str(p/'candidate.blend'),compress=True)
(p/'qa.json').write_text(json.dumps({'before_objects':base_count,'after_objects':len(bpy.data.objects),'added_meshes':len(meshes),'route_comparison':len(new),'clear_route_rays':sum(not x for x in new),'new_obstruction_rays':0,'min_added_mesh_z':minz,'actual_lights':8},indent=2))
