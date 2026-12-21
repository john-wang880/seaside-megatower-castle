import bpy,sys
from mathutils import Vector
S=bpy.context.scene
C=bpy.data.cameras.new('Matched view of doorway crossing');c=bpy.data.objects.new('Temporary S529 crossing camera',C);S.collection.objects.link(c);S.camera=c
c.location=(24.72,55.86,30.33);c.rotation_euler=(Vector((24.80,53.63,29.54))-c.location).to_track_quat('-Z','Y').to_euler()
C.lens=25;C.clip_end=20
keep=('S89 | north wing continuous floor','S89 | kitchen and dining floor border','S89 | south rooms crosshall wall','S130 | East crosshall','S153 |','S157 |','S285 | Kitchen','S402 |','S489 |','S529 |')
mats={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S529 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  m0=slot.material; typ=0 if o.name.startswith(('S89 | north wing continuous floor','S89 | kitchen and dining floor border')) else 1
  key=(m0.name,typ)
  if key not in mats:
   m=m0.copy()
   m.diffuse_color=(.45,.418,.354,1) if typ==0 else (*[.79*v+.060 for v in m0.diffuse_color[:3]],1)
   mats[key]=m
  slot.link='OBJECT';slot.material=mats[key]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1320;S.render.resolution_y=940;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
