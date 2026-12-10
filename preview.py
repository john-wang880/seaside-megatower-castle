"""Exact matched southeast shore detail; visual isolation is not saved."""
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
name=('V008 | coastal rock blades','V010 | headland','Open sea |','Broken coastal surf','S112 | rooted continuous','S292 | rooted')
for o in s.objects:o.hide_render=not o.name.startswith(name)
# Workbench preview colors approximate the existing procedural materials.
# Only this transient preview gets these swatches; both source and target use them.
for prefix,color in {
 'North sea |':(.057,.235,.288),'Breaking surf |':(.67,.81,.81),
 'Thin translucent-looking sea':(.42,.63,.66),'Fractured coastal grey-blue slate':(.22,.274,.291),
 'Meadow and slate |':(.31,.329,.251),'S121 | North-east':(.36,.322,.247),'S266 | East fan':(.315,.337,.242)
}.items():
 for m in bpy.data.materials:
  if m.name.startswith(prefix):m.diffuse_color=(*color,1)
bpy.ops.object.camera_add(location=(106,-90,42));o=bpy.context.object
o.rotation_euler=(Vector((76,-32,10))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=63;s.camera=o
s.render.engine='BLENDER_WORKBENCH';d=s.display.shading
d.light='STUDIO';d.studio_light='paint.sl';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.curvature_ridge_factor=.58;d.curvature_valley_factor=1.02
d.background_type='WORLD'
if not s.world:s.world=bpy.data.worlds.new('Preview')
s.world.color=(.07,.08,.095)
s.render.resolution_x=1400;s.render.resolution_y=920;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
