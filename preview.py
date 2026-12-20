import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched shorebirds above the east pools');c=bpy.data.objects.new('Temporary east heron camera',C);S.collection.objects.link(c);S.camera=c
c.location=(123.14,15.18,6.23);c.rotation_euler=(Vector((114.87,19.05,2.72))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=6.65;C.clip_end=44
keep=('V008 | coastal rock','Open sea |','S449 |','S363 |','S476 |','S250 |','S498 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S498 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.split(' |')[0]);m=copies.get(key)
  if not m:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*((.277,.328,.288) if key[1]=='V008' else (.091,.282,.334) if key[1]=='Open sea' else tuple(.82*v+.038 for v in m.diffuse_color[:3])),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
