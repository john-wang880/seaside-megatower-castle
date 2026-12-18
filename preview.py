import bpy,sys
from mathutils import Vector
S=bpy.context.scene;C=bpy.data.cameras.new('Matched reading corner');c=bpy.data.objects.new('Temporary reading corner camera',C);S.collection.objects.link(c);S.camera=c
c.location=(21.64,50.15,34.21);c.rotation_euler=(Vector((16.81,45.48,29.46))-c.location).to_track_quat('-Z','Y').to_euler();C.type='ORTHO';C.ortho_scale=6.22;C.clip_end=17
keep=('S89 | reading seat','S89 | window side settee','S89 | family reading table','S89 | sitting rug','S89 | north wing continuous floor','S89 | family sitting room floor border','S161 |','S463 |','S143 |','S156 |','S213 |')
for o in S.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not o.name.startswith(keep):o.hide_render=True;continue
 if o.name.startswith('S463 |'):continue
 for s in o.material_slots:
  if not s.material:continue
  m=s.material.copy()
  if 'floor' in o.name:t=(.35,.32,.26)
  elif 'rug' in o.name:t=(.31,.284,.239)
  else:t=tuple(.74*a+.058 for a in m.diffuse_color[:3])
  m.diffuse_color=(*t,1);s.link='OBJECT';s.material=m
S.render.engine='BLENDER_WORKBENCH';q=S.display.shading
q.light='STUDIO';q.studio_light='paint.sl';q.color_type='MATERIAL';q.show_shadows=False;q.show_cavity=True;q.cavity_type='BOTH';q.show_object_outline=False
S.render.resolution_x=1440;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
