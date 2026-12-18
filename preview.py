import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary southeast tide band inspection',bpy.data.cameras.new('Matched shelf colonies lens'));S.collection.objects.link(c);S.camera=c
c.location=(72.19,-70.17,13.65);c.rotation_euler=(Vector((65.01,-60.51,.22))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=18.0;c.data.clip_end=57
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith('s456 |'):continue
 if not n.startswith(('s438 |','v008 | coastal rock','s300 |','open sea |','broken coastal surf','v010 | headland')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if 'open sea' in n:t=(.142,.300,.341)
  elif 'coastal surf' in n:t=(.56,.635,.585)
  elif n.startswith('v008 |'):t=(.361,.386,.340)
  else:t=tuple(.78*q+.062 for q in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1450;S.render.resolution_y=970;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
