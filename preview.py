"""Matched room-side render. Hide unrelated distant objects only in memory."""
import sys,bpy
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1];s=bpy.context.scene
for o in list(s.objects):
 if o.type not in {'MESH','CURVE'}:o.hide_render=True;continue
 v=[o.matrix_world@Vector(a) for a in o.bound_box]
 b=[(min(a[i] for a in v),max(a[i] for a in v)) for i in range(3)]
 if any(b[i][1]<lo or b[i][0]>hi for i,(lo,hi) in enumerate(((11.5,20.7),(53.9,61.1),(28.7,32.55)))) or max(hi-lo for lo,hi in b)>40:
  o.hide_render=True
d=bpy.data.cameras.new('Room-side shelf view');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c)
c.location=(16.37,57.87,30.47);focus=Vector((16.08,56.52,30.45));c.rotation_euler=(focus-c.location).to_track_quat('-Z','Y').to_euler()
d.lens=12.6;d.clip_start=.04;d.clip_end=50;s.camera=c
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1050;s.render.resolution_y=770;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
