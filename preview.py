"""Matched render-only localized northern coastal views."""
import sys,bpy
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1];s=bpy.context.scene
target=Vector((-172.5,178.2,4))
for o in list(s.objects):
 if o.type not in {'MESH','CURVE'}:o.hide_render=True;continue
 if o.name in ('Distant ocean to the horizon','V002 | western headland with solid rock shore'):continue
 v=[o.matrix_world@Vector(a) for a in o.bound_box]
 if any(max(a[i] for a in v)<target[i]-50 or min(a[i] for a in v)>target[i]+50 for i in range(2)):
  o.hide_render=True
 if any(t in o.name.lower() for t in ('sky dome','cloud','mist','fog')):o.hide_render=True
# Workbench doesn't evaluate procedural shaders; use close diffuse approximations
# for the old water/headland only. The native scene remains unchanged.
for o in s.objects:
 if o.name.startswith(('Distant ocean to the horizon','Open sea |')):
  o.hide_render=False
  for m in o.data.materials:
   if m:m.diffuse_color=(.075,.255,.309,1)
 if o.name=='V002 | western headland with solid rock shore':
  for m in o.data.materials:
   if m and m.diffuse_color[0]>.75:
    m.diffuse_color=((.30,.32,.21,1) if 'meadow' in m.name.lower() else (.34,.325,.277,1))
d=bpy.data.cameras.new('North coastal preview');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c)
c.location=target+Vector((-72,90,67));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
d.type='ORTHO';d.ortho_scale=72;d.clip_end=400;s.camera=c
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1050;s.render.resolution_y=770;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
