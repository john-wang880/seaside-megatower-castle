import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched south bluff shell-grit banks camera');c=bpy.data.objects.new('Temporary S520 record view',C);S.collection.objects.link(c);S.camera=c
c.location=(-112.8,-186.79,17.8);c.rotation_euler=(Vector((-122.30,-168.90,5.5))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=20.6;C.clip_end=54
keep=('V002 | western headland','S414 |','S202 |','S388 |','S176 |','S520 |','Open sea |')
copies={}
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S520 |'):continue
 for slot in o.material_slots:
  if not slot.material:continue
  key=(slot.material.name,o.name.split(' |')[0]);m=copies.get(key)
  if m is not None:slot.link='OBJECT';slot.material=m;continue
  m=slot.material.copy();copies[key]=m
  if o.name.startswith(('V002 |',)):t=(.364,.377,.316)
  elif o.name.startswith('Open sea |'):t=(.114,.279,.300)
  else:t=tuple(.76*v+.049 for v in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1220;S.render.resolution_y=800;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
