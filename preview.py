import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched crosshall compass floor');c=bpy.data.objects.new('Temporary private crosshall cutaway camera',C);S.collection.objects.link(c);S.camera=c
c.location=(18.5,49.0,35.0);c.rotation_euler=(Vector((21.15,55.42,29.78))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=7.8;C.clip_end=12.5
keep=('S89 | north wing continuous floor','S89 | north rooms crosshall wall','S89 | guest door','S359 |','S448 |','S469 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S469 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if 'continuous floor' in o.name:t=(.435,.424,.367)
  elif 'crosshall wall' in o.name:t=(.500,.464,.381)
  else:t=tuple(.74*v+.05 for v in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
