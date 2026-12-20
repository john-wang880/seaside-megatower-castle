import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched lower tower landing ceiling');c=bpy.data.objects.new('Temporary lower landing camera',C);S.collection.objects.link(c);S.camera=c
c.location=(41.06,59.56,41.43);c.rotation_euler=(Vector((41.30,58.11,41.45))-c.location).to_track_quat('-Z','Y').to_euler();C.lens=9.5;C.clip_end=6
keep=('S91 | lower','S91 | flight 1','S391 |','S392 |','S485 |','S495 |','S513 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith(('S485 |','S495 |','S513 |')):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,'ceiling' in o.name)
  m=copies.get(key)
  if m is None:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*((.49,.467,.397) if key[1] else tuple(.69*v+.103 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=870;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
