import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched covered court copper rain drop documentation');c=bpy.data.objects.new('Temporary copper court camera',C);S.collection.objects.link(c);S.camera=c
c.location=(84.0,46.0,32.6);c.rotation_euler=(Vector((80.70,38.15,30.49))-c.location).to_track_quat('-Z','Y').to_euler();C.type="ORTHO";C.ortho_scale=7.05;C.clip_end=29
keep=('S180 |','S441 |','S475 |','S483 |','S507 |','S521 |','S186 |','V010 | headland')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S475 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if o.name.startswith('V002 |'):t=(.350,.366,.284)
  elif o.name.startswith('Open sea |'):t=(.131,.258,.260)
  else:t=tuple(.74*v+.047 for v in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
