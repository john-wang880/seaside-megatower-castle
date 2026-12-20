import bpy,sys
from mathutils import Vector
S=bpy.context.scene
C=bpy.data.cameras.new('Matched north wash privy door');c=bpy.data.objects.new('Temporary wash privy camera',C);S.collection.objects.link(c);S.camera=c
c.location=(30.18,65.99,30.79);c.rotation_euler=(Vector((28.98,63.18,30.22))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=4.20;C.clip_end=10
key='S517 privacy door opening degrees'
if key in S:
 S[key]=0.0;S.update_tag();bpy.context.view_layer.update()
keep=('S89 | wash privy privacy wall','S89 | private latrine floor border','S89 | washroom floor border','S89 | north wing continuous floor','S100 | west bath opaque screen','S100 | upper screen alternating ashlar','S517 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S517 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  k=slot.material.name
  if k not in copies:
   m=slot.material.copy();copies[k]=m;m.diffuse_color=(*(0.74*v+.139 for v in slot.material.diffuse_color[:3]),1)
  slot.link='OBJECT';slot.material=copies[k]
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=880;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
