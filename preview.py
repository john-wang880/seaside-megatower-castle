import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched guest crosshall cloak station');c=bpy.data.objects.new('Temporary crosshall camera',C);S.collection.objects.link(c);S.camera=c
c.location=(22.51,49.9,32.43);c.rotation_euler=(Vector((24.93,56.03,30.12))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=6.35;C.clip_end=16
keep=('S89 | north wing continuous floor','S89 | north rooms crosshall','S89 | guest door leaf','S89 | wash door leaf','S361 |','S405 |','S501 |','S538 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith(('S501 |','S538 |')):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  t=(.34,.299,.243) if 'floor' in o.name else tuple(.86*v+.035 for v in slot.material.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=820;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
