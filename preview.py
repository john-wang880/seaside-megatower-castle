import bpy,sys
from mathutils import Vector
s=bpy.context.scene
keep=('V002 | western headland with solid rock shore','Open sea |','Broken coastal surf','S280 | North headland','S296 |')
for o in s.objects:o.hide_render=not o.name.startswith(keep)
for pref,col in {'North sea |':(.057,.208,.264),'Breaking surf |':(.67,.80,.78),'Thin translucent-looking sea':(.37,.57,.59),'Fractured coastal grey-blue slate':(.19,.229,.25),'Meadow and slate |':(.325,.33,.215)}.items():
 for m in bpy.data.materials:
  if m.name.startswith(pref):m.diffuse_color=(*col,1)
terrain=bpy.data.objects['V002 | western headland with solid rock shore']
for m in terrain.data.materials:
 if m and sum(m.diffuse_color[:3])>2.1:m.diffuse_color=(.272,.293,.274,1)
bpy.ops.object.camera_add(location=(-220,201,18));o=bpy.context.object
o.rotation_euler=(Vector((-199.4,168.6,4.3))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=33;s.camera=o
s.render.engine='BLENDER_WORKBENCH';d=s.display.shading;d.light='STUDIO';d.studio_light='paint.sl'
d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.curvature_ridge_factor=.55;d.curvature_valley_factor=.93;d.background_type='WORLD'
if not s.world:s.world=bpy.data.worlds.new('Preview')
s.world.color=(.08,.09,.11)
s.render.resolution_x=1450;s.render.resolution_y=900;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
