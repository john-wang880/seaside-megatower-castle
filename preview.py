import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary south stormwash inspection',bpy.data.cameras.new('Matched oblique rain rill camera'));S.collection.objects.link(c);S.camera=c
c.location=(-82.0,-152.2,24.5);c.rotation_euler=(Vector((-97.35,-138.55,9.95))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=18.4;c.data.clip_end=53
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith('s452 |'):continue
 b=[o.matrix_world@Vector(v) for v in o.bound_box]
 if not n.startswith(('v002 | western headland','s135 |','s272 |','s284 |','v008 | coastal rock')) or max(p.x for p in b)<-115 or min(p.x for p in b)>-86 or max(p.y for p in b)<-151 or min(p.y for p in b)>-126:
  o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if n.startswith('v002 |'):t=(.407,.417,.291)
  elif 'bracken' in n:t=(.294,.409,.212)
  else:t=tuple(.78*q+.053 for q in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
