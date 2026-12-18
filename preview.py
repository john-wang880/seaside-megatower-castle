import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary lower verge inspection',bpy.data.cameras.new('Matched road shoulder lens'));S.collection.objects.link(c);S.camera=c
c.location=(-43.0,-58.9,24.4);c.rotation_euler=(Vector((-53.34,-53.8,14.5))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=14.6;c.data.clip_end=26
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name
 if n.startswith('S458 |'):continue
 if not n.startswith(('S104 |','V002 | western headland','V008 | coastal rock','Loose limestone','Small clusters','Traveler |','S62 |','S446 |','S111 |')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if n.startswith('S104 |'):t=(.57,.528,.429)
  elif n.startswith('V002 |'):t=(.314,.363,.276)
  elif n.startswith('V008 |'):t=(.337,.377,.336)
  else:t=m.diffuse_color[:3]
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
