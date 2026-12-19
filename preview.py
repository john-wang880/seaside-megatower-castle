import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched west woodland needle-bank camera');c=bpy.data.objects.new('Temporary S486 record view',C);S.collection.objects.link(c);S.camera=c
c.location=(-104.6,12.9,37.9);c.rotation_euler=(Vector((-104.4,32.1,28.0))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=26.9;C.clip_end=52
keep=('V002 | western headland','S110 |','V009 |','S309 |','S486 |','S88 | tree 252 ','S88 | tree 354 ','S88 | tree 128 ','V023 candidate | terrain-conforming','S104 | exact retained')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S486 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.split(' |')[0],o.name.endswith(' wood'));m=copies.get(key)
  if m is not None:slot.link='OBJECT';slot.material=m;continue
  m=slot.material.copy();copies[key]=m
  if o.name.startswith(('V002 |',)):t=(.318,.349,.267)
  elif o.name.startswith('S88 |'):t=(.258,.194,.131) if o.name.endswith(' wood') else (.233,.343,.251)
  elif o.name.startswith(('S104 |','V023 candidate |')):t=(.425,.382,.315)
  else:t=tuple(.76*v+.049 for v in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
