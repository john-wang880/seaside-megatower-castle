import bpy,sys
from mathutils import Vector
sc=bpy.context.scene
def keep(o):
 return o.name.startswith(('S267 |','S124 |','S89 | guest bedroom and study floor border'))
for o in sc.objects:o.hide_render=not keep(o)
data=bpy.data.cameras.new('Transom cutaway');cam=bpy.data.objects.new('Transom cutaway',data);sc.collection.objects.link(cam)
cam.location=(27.1,63.8,32.23);cam.rotation_euler=(Vector((22.0,62.4,30.68))-cam.location).to_track_quat('-Z','Y').to_euler();data.type='ORTHO';data.ortho_scale=5.7;data.clip_end=35;sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='STUDIO';s.studiolight_rotate_z=.34;s.color_type='MATERIAL';s.show_cavity=True;s.cavity_type='BOTH';s.show_shadows=True;s.background_type='WORLD';s.show_object_outline=False;sc.world.color=(.12,.145,.16)
sc.render.resolution_x=1160;sc.render.resolution_y=730;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
sc.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
