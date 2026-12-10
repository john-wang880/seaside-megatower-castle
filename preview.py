"""Matched landscape plate: near-oblique view towards the southern pine belt."""
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
for o in s.objects:
 if o.type!='MESH':o.hide_render=True;continue
 if o.hide_render:continue
 pts=[o.matrix_world@Vector(v) for v in o.bound_box]
 if any(max(q[i] for q in pts)<a or min(q[i] for q in pts)>b for i,(a,b) in enumerate([(-229,-151),(-156,-80),(0,48)])):o.hide_render=True;continue
 if o.name.startswith('V002 | western headland'):
  for m in o.data.materials:
   if m and m.diffuse_color[0]>.7:m.diffuse_color=(.32,.33,.229,1) if 'meadow' in m.name.lower() else (.365,.353,.303,1)
 if o.name.startswith(('Open sea |','Distant ocean')):
  for m in o.data.materials:
   if m:m.diffuse_color=(.072,.236,.297,1)
d=bpy.data.cameras.new('S290 matched path context');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
o.location=(-215,-154,38);target=Vector((-193,-116,16))
o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
d.type='ORTHO';d.ortho_scale=58;d.clip_start=.15;d.clip_end=130;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1090;s.render.resolution_y=730;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[sys.argv.index('--')+1]
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
