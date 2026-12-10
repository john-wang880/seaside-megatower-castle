"""Matched tower bath image, camera/cutaway materials are not saved."""
import bpy,sys
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
for o in list(s.objects):
 if o.type!='MESH':o.hide_render=True;continue
 if o.hide_render:continue
 v=[o.matrix_world@Vector(p) for p in o.bound_box]
 L=[(min(p[i] for p in v),max(p[i] for p in v)) for i in range(3)]
 if any(h<a or l>b for (l,h),(a,b) in zip(L,[(44.78,49.55),(54.2,58.05),(45.56,49.04)])) or any(h-l>18 for l,h in L):
  o.hide_render=True
d=bpy.data.cameras.new('Matched tower bath cabinet view');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
o.location=(47.67,55.57,46.99);o.rotation_euler=(Vector((48.5,57.58,46.78))-o.location).to_track_quat('-Z','Y').to_euler()
d.type='PERSP';d.lens=20.5;d.clip_start=.08;d.clip_end=22;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1080;s.render.resolution_y=740;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
