import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched refectory dispatch canopy');c=bpy.data.objects.new('Temporary pantry dispatch camera',C);S.collection.objects.link(c);S.camera=c
c.location=(29.9,48.2,30.72);c.rotation_euler=(Vector((28.85,53.44,31.12))-c.location).to_track_quat('-Z','Y').to_euler();C.type="ORTHO";C.ortho_scale=6.0;C.clip_end=12
keep=('S89 | south rooms crosshall wall','S89 | east domestic interior lining','S89 | north wing continuous floor','S107 |','S489 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S489 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,'shell' in o.name)
  m=copies.get(key)
  if m is None:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*((.49,.467,.397) if key[1] else tuple(.83*v+.044 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
