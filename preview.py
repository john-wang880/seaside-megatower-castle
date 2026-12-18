import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched runoff alder detail');c=bpy.data.objects.new('Temporary headland runoff camera',C);S.collection.objects.link(c);S.camera=c
c.location=(-247.24,-109.55,24.4);c.rotation_euler=(Vector((-241.45,-113.2,14.93))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=11.3;C.clip_end=28
keep=('V002 | western','S185 |','S206 |','S419 |','S466 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S466 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if o.name.startswith('V002 |'):t=(.377,.417,.286)
  elif 'water snapshot' in o.name:t=(.159,.307,.28)
  elif 'bank, bed' in o.name:t=(.34,.334,.233)
  else:t=tuple(.75*a+.055 for a in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
