"""Matched seaward view of the southwest headland."""
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
for o in s.objects:
 if o.type!='MESH':o.hide_render=True;continue
 if o.hide_render:continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box]
 if any(max(v[i] for v in p)<l or min(v[i] for v in p)>h for i,(l,h) in enumerate([(-320,-250),(-184,-124),(-7,42)])):o.hide_render=True
 if o.name.startswith(('Distant ocean to the horizon','Open sea |')):
  for m in o.data.materials:
   if m:m.diffuse_color=(.073,.229,.295,1)
 if o.name.startswith('V002 | western headland'):
  for m in o.data.materials:
   if m and m.diffuse_color[0]>.7:m.diffuse_color=(.35,.343,.275,1) if 'meadow' not in m.name.lower() else (.261,.333,.201,1)
d=bpy.data.cameras.new('S288 paired camera');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
o.location=(-308,-173,24);target=Vector((-276,-154,2))
o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
d.type='ORTHO';d.ortho_scale=42;d.clip_start=.15;d.clip_end=100;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1090;s.render.resolution_y=730;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[sys.argv.index('--')+1]
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
