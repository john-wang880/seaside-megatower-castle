import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched private crosshall cove interior');c=bpy.data.objects.new('Temporary crosshall camera',C);S.collection.objects.link(c);S.camera=c
c.location=(14.15,55.15,30.45);c.rotation_euler=(Vector((9.6,55.15,31.46))-c.location).to_track_quat('-Z','Y').to_euler();C.lens=17;C.clip_end=24
keep=('S89 | wing ceiling','S89 | private wing corridor wall','S89 | north wing continuous floor','S89 | south rooms crosshall','S89 | north rooms crosshall','S89 | ceiling lantern','S481 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S481 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  t=(.34,.299,.243) if 'floor' in o.name else ((.495,.465,.381) if 'ceiling' not in o.name else (.458,.439,.369))
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
