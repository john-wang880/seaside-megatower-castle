import bpy,sys
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[-2]); name=sys.argv[-1]
s=bpy.context.scene
for o in bpy.data.objects:
 o.hide_render=not any(n.name.startswith(('S194 |','S297 |')) for n in o.users_collection)
cam=bpy.data.objects.new("Temporary evidence camera",bpy.data.cameras.new("Temporary evidence lens"));s.collection.objects.link(cam);s.camera=cam
cam.location=(28.05,44.99,30.79)
cam.rotation_euler=(Vector((31.05,45.97,30.046))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=1.92
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1100;s.render.resolution_y=760;s.render.resolution_percentage=100
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.35;sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.2;sh.curvature_valley_factor=1.0;sh.show_shadows=True;sh.show_specular_highlight=True;sh.background_type='WORLD'
s.render.image_settings.file_format='PNG';s.render.filepath=str(P/name)
bpy.ops.render.render(write_still=True)
