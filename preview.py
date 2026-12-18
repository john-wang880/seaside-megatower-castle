import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary relief drying landing inspection',bpy.data.cameras.new('Matched cloak niche lens'));S.collection.objects.link(c);S.camera=c
c.location=(29.82,55.64,47.91);c.rotation_euler=(Vector((33.21,56.24,47.02))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=3.17;c.data.clip_end=4.5
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name
 if n.startswith('S461 |'):continue
 if not n.startswith(('S144 | grounded ashlar','S144 | two open','S144 | bronze hanging','S91 | relief partition south')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if n.startswith('S91 |'):t=(.559,.536,.454)
  elif 'bronze hanging' in n:t=(.48,.362,.169)
  else:t=tuple(.79*x+.047 for x in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
