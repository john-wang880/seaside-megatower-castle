import bpy,sys
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
keepers={o for c in bpy.data.collections if c.name.startswith(('S90 ','S99 ','S200 ','S255 ','S275 ')) for o in c.objects}
for ob in tuple(s.objects):
 if ob not in keepers:ob.hide_render=True
cam=bpy.data.cameras.new('review');o=bpy.data.objects.new('review',cam);s.collection.objects.link(o)
target=Vector((35.5,60.1,42.08));o.location=(27.32,58.64,41.75);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=22;cam.clip_start=.06;cam.clip_end=100;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1120;s.render.resolution_y=720;s.render.resolution_percentage=100
d=s.display.shading;d.light='STUDIO';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.background_type='WORLD'
s.render.image_settings.file_format='PNG';s.render.filepath=out
bpy.ops.render.render(write_still=True)
