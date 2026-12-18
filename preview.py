import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary prep shelf inspection',bpy.data.cameras.new('Matched cool-end shelf lens'));S.collection.objects.link(c);S.camera=c
c.location=(29.49,45.31,31.43);c.rotation_euler=(Vector((28.16,42.42,30.64))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=2.10;c.data.clip_end=4.04
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name
 if n.startswith('S459 |'):continue
 if not n.startswith(('S101 | prep wall built-in','S101 | shelf stone wall','S101 | staggered dressed rear','S101 | bonded rear wall','S101 | jade cornice','S101 | stone crown','S101 | grounded wide store jar','S101 | prep full stone','S94 | prep cutting')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if 'dressed rear' in n or 'wall core' in n:t=(.52,.491,.400)
  elif 'built-in' in n or 'full stone' in n or 'wall corbel' in n:t=(.626,.591,.488)
  else:t=m.diffuse_color[:3]
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
