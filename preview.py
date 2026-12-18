import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary west salt garden comparison',bpy.data.cameras.new('Matched west salt garden overlook'));S.collection.objects.link(c);S.camera=c
c.location=(-239.1,-81.4,31.5);c.rotation_euler=(Vector((-236.2,-66.7,21.3))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=22.4;c.data.clip_end=34
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name
 if n.startswith('S464 |'):continue
 if not n.startswith(('S278 |','S185 |','S357 |','V002 | western headland')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if n.startswith('V002 |'):t=(.273,.309,.220)
  elif n.startswith('S234 |'):t=(.612,.535,.391)
  elif n.startswith('S216 |') and 'crown' not in n:t=m.diffuse_color[:3]
  else:t=tuple(.75*a+.055 for a in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
