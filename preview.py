import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary West contour stair inspection',bpy.data.cameras.new('Matched contour stair handhold camera'));S.collection.objects.link(c);S.camera=c
c.location=(-64.62,-19.92,22.6);c.rotation_euler=(Vector((-69.94,-22.6,21.47))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=6.25;c.data.clip_end=27
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith(('s453 |','s511 |')):continue
 if not n.startswith(('s97 | contour','s97 | entry','s98 | restored','s98 | recessed','s331 | primary west','v002 | western headland','v008 | coastal rock')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if n.startswith('v002 |'):t=(.339,.389,.266)
  elif n.startswith('s97 | contour'):t=(.482,.436,.357)
  elif n.startswith('s97 | entry'):t=(.551,.512,.428)
  else:t=tuple(.82*q+.05 for q in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
