import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary crosshall seat comparison',bpy.data.cameras.new('Matched domestic passage lens'));S.collection.objects.link(c);S.camera=c
c.location=(12.58,54.13,31.07);c.rotation_euler=(Vector((16.43,56.02,29.81))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=4.84;c.data.clip_end=7.25
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith('s448 |'):continue
 if not n.startswith(('s89 | north wing continuous floor','s89 | north rooms crosshall','s89 | owner door','s89 | guest door','s326 |','s130 | west crosshall','s89 | south rooms crosshall')):o.hide_render=True;continue
 b=[o.matrix_world@Vector(v) for v in o.bound_box]
 if 'south rooms crosshall' in n:o.hide_render=True;continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if 'handhold' in n or 'door leaf' in n:t=(.390,.235,.119)
  elif 'floor' in n:t=(.379,.347,.292)
  elif 'wall' in n or 'crosshall span' in n:t=(.549,.478,.378)
  else:t=tuple(.79*x+.049 for x in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1430;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
