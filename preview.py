import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched northwestern shale slope record');c=bpy.data.objects.new('Temporary S526 slope view',C);S.collection.objects.link(c);S.camera=c
c.location=(-145.3,40.0,64.6);c.rotation_euler=(Vector((-139.65,56.6,36.30))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='ORTHO';C.ortho_scale=24.;C.clip_end=88
keep=('V002 | western headland','S49 |','S50 |','S51 |','S52 |','S53 |','S66 |','S322 |','S454 |','S98 |','S522 |','S526 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S526 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  veg=1 if any(k in o.name.lower() for k in ('needle','foliage','frond','leaves')) else 2 if any(k in o.name.lower() for k in ('trunk','bark','wood')) else 0
  key=(slot.material.name,o.name.split(' |')[0],veg)
  if key not in copies:
   m=slot.material.copy()
   if o.name.startswith('V002 |'):t=(.37,.39,.30)
   elif veg==1:t=(.245,.340,.235)
   elif veg==2:t=(.34,.277,.200)
   else:t=tuple(.80*v+.040 for v in m.diffuse_color[:3])
   m.diffuse_color=(*t,1);copies[key]=m
  slot.link='OBJECT';slot.material=copies[key]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1360;S.render.resolution_y=890;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
