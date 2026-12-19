import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched vaulted bath ledge');c=bpy.data.objects.new('Temporary bath interior camera',C);S.collection.objects.link(c);S.camera=c
c.location=(30.36,59.71,30.98);c.rotation_euler=(Vector((31.42,61.39,30.49))-c.location).to_track_quat('-Z','Y').to_euler();C.lens=20;C.clip_end=8
keep=('S100 | east','S100 | continuous stepped','S100 | pool','S100 | water','S100 | north jade','S100 | dressed vaulted','S183 |','S319 |','S424 |','S491 |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S100 | east privacy') or 'stationary hinge' in o.name: o.hide_render=True;continue
 if o.name.startswith('S491 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,'wall' in o.name,'water surface' in o.name)
  m=copies.get(key)
  if m is None:
   m=slot.material.copy();copies[key]=m
   m.diffuse_color=(*((.358,.579,.559) if key[2] else ((.516,.475,.397) if key[1] else tuple(.86*v+.051 for v in m.diffuse_color[:3]))),1)
  slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
