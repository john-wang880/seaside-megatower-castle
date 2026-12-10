"""Matched windowless cutaway around the existing bath dry-side folding niche."""
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
keep=('S109 |','S295 |','S158 |','S100 | deep washstand','S100 | folded linen','S100 | laundry')
for o in s.objects:o.hide_render=not o.name.startswith(keep)
for m in bpy.data.materials:
 if m.name.startswith('S295 |'):continue
 if 'limestone' in m.name.lower():m.diffuse_color=(.55,.49,.39,1)
 if 'washroom' in m.name.lower() and 'oak' in m.name.lower():m.diffuse_color=(.31,.17,.079,1)
bpy.ops.object.camera_add(location=(30.60,56.21,32.04));o=bpy.context.object
o.rotation_euler=(Vector((27.83,59.09,30.37))-o.location).to_track_quat('-Z','Y').to_euler()
o.data.type='ORTHO';o.data.ortho_scale=3.34;s.camera=o
s.render.engine='BLENDER_WORKBENCH';d=s.display.shading
d.light='STUDIO';d.studio_light='paint.sl';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True
d.cavity_type='BOTH';d.curvature_ridge_factor=.59;d.curvature_valley_factor=1
d.background_type='WORLD'
if not s.world:s.world=bpy.data.worlds.new('Preview')
s.world.color=(.115,.125,.15)
s.render.resolution_x=1500;s.render.resolution_y=1000;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
