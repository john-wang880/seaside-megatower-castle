import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary harvest drying rail inspection',bpy.data.cameras.new('Matched harvest lens'));S.collection.objects.link(c);S.camera=c
c.location=(-60.04,-60.82,16.82);c.rotation_euler=(Vector((-57.62,-63.03,15.86))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=4.92;c.data.clip_end=22
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if 'weather roof' in n:o.hide_render=True;continue
 if n.startswith(('s446 |','s503 |','s537 |')):continue
 if not n.startswith(('s111 |','s381 |','s425 |','v002 | western headland','s396 |')):o.hide_render=True;continue
 for slot in o.material_slots:
  if not slot.material:continue
  m=slot.material.copy()
  if 'weather roof' in n:t=(.223,.427,.405)
  elif 'eave bearing' in n or 'roof frame' in n:t=(.353,.215,.097)
  elif 'oak working' in n or 'turning head' in n or 'sorting' in n:t=(.440,.304,.170)
  elif 'downpipe' in n or 'copper' in n:t=(.440,.357,.223)
  elif n.startswith('v002 |'):t=(.308,.360,.256)
  elif n.startswith('s425 |') or 'reed' in n or 'water' in n:t=tuple(.82*x+.052 for x in m.diffuse_color[:3])
  else:t=(.516,.444,.352)
  m.diffuse_color=(*t,1);slot.link='OBJECT';slot.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1410;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
