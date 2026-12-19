import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched north guest writing surface');c=bpy.data.objects.new('Temporary guest study stationery record',C);S.collection.objects.link(c);S.camera=c
c.location=(21.42,66.56,31.16);c.rotation_euler=(Vector((21.18,67.883,29.972))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=1.45;C.clip_end=5.5
keep=('S89 | guest study','S293 |','S493 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S493 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.startswith('S89 | guest study desk top'));m=copies.get(key)
  if m is None:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*((.313,.182,.106) if key[1] else tuple(.85*v+.035 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
