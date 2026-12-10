"""Matched inside views, looking upward as the watch stair turns. Render-only."""
import sys,bpy
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
for ob in list(s.objects):
 if ob.type not in {'MESH','CURVE'}: ob.hide_render=True;continue
 points=[ob.matrix_world@Vector(v) for v in ob.bound_box]
 b=[(min(v[i] for v in points),max(v[i] for v in points)) for i in range(3)]
 if any(b[i][1]<a or b[i][0]>h for i,(a,h) in enumerate(((39.9,44.9),(57.8,59.95),(45.3,49.5)))) or max(hi-lo for lo,hi in b)>16:
  ob.hide_render=True
d=bpy.data.cameras.new('Matched watch landing view'); o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
o.location=(40.36,59.05,46.69)
o.rotation_euler=(Vector((43.14,58.93,48.39))-o.location).to_track_quat('-Z','Y').to_euler()
d.lens=15;d.clip_start=.04;d.clip_end=60;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1040;s.render.resolution_y=760;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
