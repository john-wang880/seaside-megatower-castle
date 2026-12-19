import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched under-roof framing view');c=bpy.data.objects.new('Temporary covered-court view',C);S.collection.objects.link(c);S.camera=c
c.location=(80.74,26.24,29.62);c.rotation_euler=(Vector((80.74,34.8,32.5))-c.location).to_track_quat('-Z','Y').to_euler();C.clip_end=42;C.lens=18
keep=('S180 |','S441 |','S475 |','S483 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S483 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  m.diffuse_color=(*(v*.77+.045 for v in m.diffuse_color[:3]),1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
