"""Identical landscape cut on both exact versions; display overrides are never saved."""
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
keep=('V010 | headland','V008 | coastal rock','Open sea |','Broken coastal surf','S294 | rooted','S123 |','S180 |')
for o in s.objects:o.hide_render=not o.name.startswith(keep)
for prefix,color in {'North sea |':(.057,.19,.235),'Breaking surf |':(.52,.69,.71),'Fractured coastal grey-blue slate':(.19,.24,.255),'Meadow and slate |':(.27,.30,.19),'S121 | North-east':(.33,.32,.19),'S266 | East fan':(.315,.337,.242)}.items():
 for m in bpy.data.materials:
  if m.name.startswith(prefix):m.diffuse_color=(*color,1)
bpy.ops.object.camera_add(location=(130,56,54));o=bpy.context.object
o.rotation_euler=(Vector((89,54,19))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=40;s.camera=o
s.render.engine='BLENDER_WORKBENCH';d=s.display.shading
d.light='STUDIO';d.studio_light='paint.sl';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.curvature_ridge_factor=.72;d.curvature_valley_factor=.91
d.background_type='WORLD'
if not s.world:s.world=bpy.data.worlds.new('Preview')
s.world.color=(.07,.08,.095)
s.render.resolution_x=1450;s.render.resolution_y=920;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
