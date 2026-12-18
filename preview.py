import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary north terrace inspection',bpy.data.cameras.new('Matched north spray terrace lens'));S.collection.objects.link(c);S.camera=c
c.location=(-27,115,30);c.rotation_euler=(Vector((-53,109.8,3.2))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=33;c.data.clip_end=50
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name
 if n.startswith('S460 |'):continue
 if not n.startswith(('S347 |','S348 |','V002 | western headland','V010 | headland','Open sea |','S197 |','Coastal foam')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if n.startswith('Open sea |'):t=(.206,.420,.453)
  elif n.startswith('S347 |'):
   a=m.diffuse_color; t=(.20+.34*a[0],.24+.36*a[1],.232+.43*a[2])
  elif n.startswith('V002 |'):t=(.32,.387,.309)
  elif n.startswith('S197 |'):t=(.34,.384,.379)
  else:t=m.diffuse_color[:3]
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
