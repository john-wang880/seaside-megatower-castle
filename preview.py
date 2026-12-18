import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched robe bay detail');c=bpy.data.objects.new('Temporary guest wash robe bay camera',C);S.collection.objects.link(c);S.camera=c
c.location=(32.3,57.56,32.02);c.rotation_euler=(Vector((27.69,60.01,29.73))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=2.74;C.clip_end=13
keep=('S89 | washroom floor','S89 | north wing continuous floor','S89 | guest wash divider end','S89 | wash dressing bench','S109 |','S295 |','S366 |','S465 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S465 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  t=(.415,.395,.346) if 'floor' in o.name else tuple(.75*a+.066 for a in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
