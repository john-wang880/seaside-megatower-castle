import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary upper washroom inspection',bpy.data.cameras.new('Matched basin alcove lens'));S.collection.objects.link(c);S.camera=c
c.location=(45.64,54.89,48.57);c.rotation_euler=(Vector((49.15,56.24,46.96))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=3.55;c.data.clip_end=6.4
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith('s457 |'):continue
 if not n.startswith(('s92 | basin','s92 | real hollow hand','s92 | suite continuous tiled floor','s92 | east low window wall','s92 | east window pier','s92 | high window sill','s92 | high window south','s92 | high window north')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if 'hollow hand' in n:t=(.624,.666,.596)
  elif 'faucet' in n:t=(.527,.385,.186)
  elif 'vanity' in n:t=(.473,.422,.336)
  elif 'floor' in n:t=(.465,.463,.369)
  else:t=(.608,.579,.505)
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
