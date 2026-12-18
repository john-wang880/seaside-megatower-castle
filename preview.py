import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched lee terrace documentation');c=bpy.data.objects.new('Temporary west woodland lee camera',C);S.collection.objects.link(c);S.camera=c
c.location=(-165.9,-45.6,31.7);c.rotation_euler=(Vector((-172.35,-61.28,18.18))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=22.0;C.clip_end=35
keep=('V002 | western headland','S129 | 08','S129 | 09','S129 | 10','S129 | 11','S129 | 12','S450 | 01','S432 | Drift 3','S470 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S470 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if o.name.startswith('V002 |'):t=(.324,.362,.269)
  else:t=tuple(.77*v+.042 for v in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
