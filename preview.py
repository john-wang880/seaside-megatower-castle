import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched southwest runoff apron review');c=bpy.data.objects.new('Temporary S528 southwest wash camera',C);S.collection.objects.link(c);S.camera=c
c.location=(-270.6,-137.8,32.4);c.rotation_euler=(Vector((-252.75,-124.9,11.2))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='ORTHO';C.ortho_scale=25.6;C.clip_end=78
keep=('V002 | western headland','S206 |','S244 |','S360 |','S430 |','S419 |','S528 |')
mats={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S528 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.split(' |')[0]);m=mats.get(key)
  if not m:
   m=slot.material.copy()
   if o.name.startswith('V002 |'):r=(.390,.399,.316)
   else:r=tuple(.80*v+.041 for v in m.diffuse_color[:3])
   m.diffuse_color=(*r,1);mats[key]=m
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1360;S.render.resolution_y=920;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
