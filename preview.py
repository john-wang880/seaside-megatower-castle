import bpy,sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];out=args[0];s=bpy.context.scene
keepers={o for c in bpy.data.collections if c.name.startswith(('S194 ','S277 ')) for o in c.objects}
for o in tuple(s.objects):
 if o not in keepers:o.hide_render=True
if len(args)>1 and args[1]=='closed':
 o=bpy.data.objects.get('S277 | Front wing travel')
 if o:o.location.y=o['closed_y']
cam=bpy.data.cameras.new('review');o=bpy.data.objects.new('review',cam);s.collection.objects.link(o)
target=Vector((30.65,46,30.25));o.location=(27.45,44.24,30.56);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=35;cam.clip_start=.08;cam.clip_end=100;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1120;s.render.resolution_y=770;s.render.resolution_percentage=100
d=s.display.shading;d.light='STUDIO';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.background_type='WORLD'
s.render.image_settings.file_format='PNG';s.render.filepath=out
bpy.ops.render.render(write_still=True)
