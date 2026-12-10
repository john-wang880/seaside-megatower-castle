import bpy,sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];out=args[0];x,y,z=map(float,args[1:4]);s=bpy.context.scene
for o in tuple(s.objects):
 if 'western headland with solid rock shore' not in o.name.lower() and not o.name.startswith('S278 |'):
  o.hide_render=True
cam=bpy.data.cameras.new('focused coastal review');o=bpy.data.objects.new('focused coastal review',cam);s.collection.objects.link(o)
target=Vector((x,y,z-.15));o.location=target+Vector((-13,-17,10));o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=28;cam.clip_end=500;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1220;s.render.resolution_y=840;s.render.resolution_percentage=100
d=s.display.shading;d.light='STUDIO';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.background_type='VIEWPORT';d.background_color=(.105,.168,.202)
s.render.image_settings.file_format='PNG';s.render.filepath=out;bpy.ops.render.render(write_still=True)
