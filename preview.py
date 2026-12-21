import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched Atlas Hall window settle');c=bpy.data.objects.new('Temporary Atlas center window camera',C);S.collection.objects.link(c);S.camera=c
c.location=(33.98,55.18,42.98);c.rotation_euler=(Vector((35.27,60.40,41.39))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=5.47;C.clip_end=11
keep=('S90 | upper hall limestone floor','S90 | north low wall','S90 | north high wall','S90 | north window pier','S90 | window 1','S90 | window 2','S200 | Bay 2','S200 | Bay 3','S255 | Bay 2','S255 | Bay 3','S265 |','S275 | Pier 3','S307 |','S535 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S535 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  k=(slot.material.name,o.name.split(' |')[0])
  if k not in copies:
   m=slot.material.copy();copies[k]=m
   m.diffuse_color=(*(tuple(.76*v+.112 for v in slot.material.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=copies[k]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=880;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
