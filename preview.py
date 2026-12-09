import bpy,sys
from mathutils import Vector
s=bpy.context.scene
out=sys.argv[sys.argv.index('--')+1]
c=bpy.data.cameras.new('Preview');o=bpy.data.objects.new('Preview',c);s.collection.objects.link(o);s.camera=o
o.location=(-133,-222,53);o.rotation_euler=(Vector((-117.5,-143.0,7.5))-o.location).to_track_quat('-Z','Y').to_euler()
c.type='ORTHO';c.ortho_scale=83;c.clip_end=450
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.studiolight_rotate_z=.4
s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.color_type='MATERIAL'
s.display.shading.background_type='WORLD';s.world.color=(.13,.16,.18)
s.render.resolution_x=1080;s.render.resolution_y=675;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=out
bpy.ops.render.render(write_still=True)
