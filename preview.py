import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched Atlas Hall stair threshold');c=bpy.data.objects.new('Temporary Atlas west threshold camera',C);S.collection.objects.link(c);S.camera=c
c.location=(29.02,58.48,42.23);c.rotation_euler=(Vector((25.96,59.02,40.47))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=4.36;C.clip_end=11
keep=('S90 | upper threshold platform','S90 | upper hall limestone floor','S90 | west wall','S90 | flight 3 continuous stone steps','S90 | flight 3 side lining','S90 | flight rail 3','S90 | wall rail','S90 | door bearing lintel','S150 |','S165 |','S307 |','S519 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S519 |'):continue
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
