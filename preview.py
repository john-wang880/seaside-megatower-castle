import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched north bluff folded slate shelter camera');c=bpy.data.objects.new('Temporary S539 record view',C);S.collection.objects.link(c);S.camera=c
c.location=(-149.0,189.2,24.2);c.rotation_euler=(Vector((-155.1,168.1,17.9))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=25.6;C.clip_end=52
keep=('V002 | western headland','S246 |','S426 |','S472 |','S480 |','S508 |','S539 |','S280 |','Broken coastal surf','Open sea |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S539 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if o.name.startswith('V002 |'):t=(.318,.349,.267)
  else:t=tuple(.76*v+.049 for v in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
