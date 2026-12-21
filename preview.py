import bpy,sys
from mathutils import Vector
S=bpy.context.scene
c=bpy.data.objects.new('Temporary guest half-tester inspection',bpy.data.cameras.new('Matched guest canopy camera'));S.collection.objects.link(c);S.camera=c
c.location=(27.52,64.6,32.10);c.rotation_euler=(Vector((24.59,67.20,30.24))-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=4.87;c.data.clip_end=12
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name.lower()
 if n.startswith(('s455 |','s505 |','s533 |')):continue
 if not n.startswith(('s89 | guest bed','s89 | guest study','s89 | north wing continuous floor','s293 |','s89 | guest bedroom and study floor','s89 | north low interior lining','s89 | north high interior lining','s89 | north window pier lining','s89 | window 1','s89 | owner guest divider','s493 |')):o.hide_render=True;continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if 'continuous floor' in n:t=(.433,.402,.348)
  elif 'blanket' in n:t=(.298,.432,.398)
  elif 'mattress' in n or 'pillow' in n:t=(.601,.546,.409)
  else:t=tuple(.80*q+.055 for q in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=960;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
