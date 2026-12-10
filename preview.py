"""Matched south-facing coastal cutaways, no changes saved."""
import bpy,sys
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
for o in list(s.objects):
 if o.type!='MESH':o.hide_render=True;continue
 if o.hide_render:continue
 box=[o.matrix_world@Vector(a) for a in o.bound_box]
 if any(max(v[i] for v in box)<lo or min(v[i] for v in box)>hi for i,(lo,hi) in enumerate(((-155,-89),(-163,-130),(-1,21)))):o.hide_render=True
# Render-only diffuse approximations for older node-based materials.
for o in s.objects:
 if o.name.startswith(('Distant ocean to the horizon','Open sea |')):
  for m in o.data.materials:
   if m:m.diffuse_color=(.075,.255,.309,1)
 if o.name=='V002 | western headland with solid rock shore':
  for m in o.data.materials:
   if m and not m.name.startswith('S282') and m.diffuse_color[0]>.75:
    m.diffuse_color=(.30,.32,.21,1) if 'meadow' in m.name.lower() else (.34,.325,.277,1)
d=bpy.data.cameras.new('Matched seaward slope view');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c)
c.location=(-153,-183,29);focus=Vector((-119,-146,7.5));c.rotation_euler=(focus-c.location).to_track_quat('-Z','Y').to_euler()
d.type='ORTHO';d.ortho_scale=61;d.clip_start=.1;d.clip_end=180;s.camera=c
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1050;s.render.resolution_y=710;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
