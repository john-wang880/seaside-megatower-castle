"""Matched pantry pocket cameras. Temporary render changes are not saved."""
import sys,bpy
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1];s=bpy.context.scene
for o in list(s.objects):
 if o.type not in {'MESH','CURVE'}:o.hide_render=True;continue
 v=[o.matrix_world@Vector(a) for a in o.bound_box];b=[(min(a[i] for a in v),max(a[i] for a in v)) for i in range(3)]
 if any(b[i][1]<lo or b[i][0]>hi for i,(lo,hi) in enumerate(((21.1,24.4),(38.6,41.84),(28.75,31.48)))) or max(hi-lo for lo,hi in b)>38:o.hide_render=True
d=bpy.data.cameras.new('Pantry loading bay view');co=bpy.data.objects.new(d.name,d);s.collection.objects.link(co)
co.location=(21.48,39.40,30.61);focus=Vector((23.38,40.25,29.86));co.rotation_euler=(focus-co.location).to_track_quat('-Z','Y').to_euler()
d.lens=17.5;d.clip_start=.055;d.clip_end=40;s.camera=co
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1040;s.render.resolution_y=765;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
