import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched pantry receiving deck');c=bpy.data.objects.new('Temporary pantry pocket record',C);S.collection.objects.link(c);S.camera=c
c.location=(20.83,39.36,30.74);c.rotation_euler=(Vector((23.51,40.24,29.96))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=3.38;C.clip_end=5
keep=('S117 |','S211 |','S283 |','S420 |','S499 |','S509 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith(('S499 |','S509 |')):continue
 for slot in o.material_slots:
  if not slot.material:continue
  n=slot.material.name;m=copies.get(n)
  if m is None:
   m=slot.material.copy();copies[n]=m;m.diffuse_color=(*(tuple(.78*v+.039 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
