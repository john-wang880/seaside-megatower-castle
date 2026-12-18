import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched prep wall cove documentation');c=bpy.data.objects.new('Temporary kitchen worktop camera',C);S.collection.objects.link(c);S.camera=c
c.location=(29.65,46.14,31.09);c.rotation_euler=(Vector((27.16,42.68,30.18))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=4.19;C.clip_end=7
keep=('S101 | bonded rear wall','S101 | staggered dressed rear wall','S101 | prep','S101 | shelf stone','S101 | grounded wide store jar','S101 | shelf','S101 | wash','S101 | hearth','S94 | prep cutting','S459 |','S471 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S471 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if 'rear wall' in o.name:t=(.458,.431,.375)
  else:t=tuple(.79*v+.045 for v in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
