import bpy, sys
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
for ob in tuple(s.objects):
 if not any(t in ob.name for t in ("western headland with solid rock shore","Western foreground | sweeping grassy slope","S274 |","Distant ocean to the horizon")):ob.hide_render=True
cam=bpy.data.cameras.new('review');o=bpy.data.objects.new('review',cam);s.collection.objects.link(o)
target=Vector((-274,50,6));o.location=(-335,11,41);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=86;cam.clip_end=3000;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1250;s.render.resolution_y=800;s.render.resolution_percentage=100
d=s.display.shading;d.light='STUDIO';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.background_type='WORLD'
s.render.image_settings.file_format='PNG';s.render.filepath=out
bpy.ops.render.render(write_still=True)
