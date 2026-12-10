"""Matched household threshold cutaway; no native changes."""
import bpy,sys
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
for o in list(s.objects):
 if o.type!='MESH':o.hide_render=True;continue
 if o.hide_render:continue
 b=[o.matrix_world@Vector(v) for v in o.bound_box]
 bounds=[(min(v[i] for v in b),max(v[i] for v in b)) for i in range(3)]
 if any(hi<l or lo>h for (lo,hi),(l,h) in zip(bounds,[(20.0,30.9),(49.0,57.0),(28.5,32.086)])) or (bounds[2][1]-bounds[2][0]>6 and not o.name.startswith('S285')) or o.name=='S89 | wing ceiling' or o.name.startswith('S153 |'):
  o.hide_render=True
d=bpy.data.cameras.new('Matched kitchen doorway view');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
o.location=(24.56,50.88,30.65)
o.rotation_euler=(Vector((24.82,53.89,30.46))-o.location).to_track_quat('-Z','Y').to_euler()
d.type='PERSP';d.lens=22;d.clip_start=.16;d.clip_end=26;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1070;s.render.resolution_y=760;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
