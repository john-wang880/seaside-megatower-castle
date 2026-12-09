import bpy,sys
from mathutils import Vector
scene=bpy.context.scene
keep=('S263 |','S89 | family bookcase carcass','S89 | family sitting room floor border','S89 | north wing continuous floor','S89 | south domestic interior lining','S94 | excavated S89 | south domestic interior lining','S149 |')
for o in scene.objects:
 o.hide_render=o.type!='MESH' or not o.name.startswith(keep)
bpy.ops.object.camera_add(location=(13.57,47.85,31.53))
cam=bpy.context.object;cam.rotation_euler=(Vector((11.14,42.97,30.1))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=5.28;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';d=scene.display.shading;d.light='STUDIO';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.show_specular_highlight=True;d.background_type='WORLD';scene.world.color=(.15,.17,.21)
scene.render.resolution_x=1080;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.filepath=sys.argv[sys.argv.index('--')+1]
bpy.ops.render.render(write_still=True)
