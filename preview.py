import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched west lee foxglove clearing');c=bpy.data.objects.new('Temporary foxglove hollow camera',C);S.collection.objects.link(c);S.camera=c
c.location=(-157.76,-96.0,31.7);c.rotation_euler=(Vector((-157.0,-76.96,16.34))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=21.8;C.clip_end=60
keep=('V002 | western headland','S129 |','S470 |','S482 |','S104 | old meadow exact outside scoped grass tips','S450 |','S268 |','S494 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S494 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.startswith('V002 |'));m=copies.get(key)
  if m is None:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*((.255,.319,.202) if key[1] else tuple(.78*v+.047 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
