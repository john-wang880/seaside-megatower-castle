import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary glade inspection',bpy.data.cameras.new('Matched copper oak lens'));S.collection.objects.link(c);S.camera=c
c.location=(-86.6,-107.8,39.7);c.rotation_euler=(Vector((-110.7,-77.6,18.32))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=46;c.data.clip_end=100
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith('s447 |'):continue
 if not n.startswith(('s226 |','v002 | western headland','v008 | coastal rock')):o.hide_render=True;continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if n.startswith('v002 |'):t=(.325,.357,.245)
  elif 'lichen' in n or n.startswith('v008 |'):t=(.326,.337,.303)
  elif 'crown' in n:t=tuple(.83*x+.054 for x in m.diffuse_color[:3])
  else:t=tuple(.81*x+.032 for x in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1510;S.render.resolution_y=990;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
