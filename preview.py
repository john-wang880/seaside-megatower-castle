import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched beacon quay steps approach view');c=bpy.data.objects.new('Temporary S541 record view',C);S.collection.objects.link(c);S.camera=c
c.location=(129.74,179.88,5.08);c.rotation_euler=(Vector((124.81,183.89,.79))-c.location).to_track_quat('-Z','Y').to_euler()
C.type='ORTHO';C.ortho_scale=7.45;C.clip_end=60
keep=('S343 |','S182 |','S541 |','S61 |','S54 |','V016 |','Western citadel_West_Sea stack basalt','Open sea |')
mats={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S541 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  k=(o.name.split(' |')[0],slot.material.name)
  if k not in mats:
   m=slot.material.copy()
   if o.name.startswith('Open sea'):m.diffuse_color=(.224,.380,.443,1)
   elif o.name.startswith('Western citadel'):m.diffuse_color=(.345,.353,.326,1)
   else:m.diffuse_color=(*(.77*v+.056 for v in m.diffuse_color[:3]),1)
   mats[k]=m
  slot.link='OBJECT';slot.material=mats[k]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
