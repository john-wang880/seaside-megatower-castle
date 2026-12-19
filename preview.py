import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched north blind bay diptych');c=bpy.data.objects.new('Temporary north tide diptych view',C);S.collection.objects.link(c);S.camera=c
c.location=(40.86,56.12,41.67);c.rotation_euler=(Vector((41.21,59.674,41.37))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=4.20;C.clip_end=8
keep=('S91 | lower north landing wall','S91 | lower east landing wall','S91 | lower landing','S392 |','S485 |','S495 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S495 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.startswith('S91 |'));m=copies.get(key)
  if m is None:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*((.465,.435,.360) if key[1] else tuple(.85*v+.045 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
