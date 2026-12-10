"""A matched kitchen cutaway. Camera, overrides and cuts are preview-only."""
import bpy,sys,math
from mathutils import Vector
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
for o in list(s.objects):
 if o.type!='MESH':o.hide_render=True;continue
 if o.hide_render:continue
 n=o.name
 if not n.startswith(("S89 | living kitchen divider","S89 | kitchen and dining floor","S148 |","S273 |","S289 |")):o.hide_render=True;continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box]
 b=[(min(q[i] for q in p),max(q[i] for q in p)) for i in range(3)]
 if any(hi<a or lo>z for (lo,hi),(a,z) in zip(b,[(19.60,22.8),(42.28,48.5),(28.94,31.85)])):
  o.hide_render=True;continue
 if (b[0][1]-b[0][0]>13 or b[1][1]-b[1][0]>32) and 'floor' not in n.lower():o.hide_render=True
 if n.startswith('S89 | living kitchen divider'): 
  for m in o.data.materials:
   if m:m.diffuse_color=(.62,.54,.43,1)
 if n.startswith('S148'):
  for m in o.data.materials:
   if m and m.diffuse_color[0]>.75:m.diffuse_color=(.26,.29,.28,1) if 'stone' in n.lower() else (.33,.21,.12,1)
d=bpy.data.cameras.new('S289 paired camera');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
o.location=(24.38,42.97,32.25);target=Vector((20.24,44.72,29.88))
o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
d.type='ORTHO';d.ortho_scale=4.5;d.clip_start=.2;d.clip_end=13;s.camera=o
if len(args)>1:
 a=next(o for o in s.objects if o.name.startswith('S289 | Hinge axis'));a.rotation_euler.y=math.radians(-90)
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1060;s.render.resolution_y=710;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=args[0]
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
