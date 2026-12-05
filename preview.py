import bpy,sys
from mathutils import Vector
s=bpy.context.scene
dest,phase=sys.argv[sys.argv.index('--')+1:]
o=bpy.data.objects.get('S177 | Sliding leaf control')
if o:
 o['Open']=0. if phase=='closed' else 1.
 o.update_tag();bpy.context.view_layer.update()
for o in s.objects:
 if o.type=='VOLUME' or any(k in o.name.lower() for k in ['atmosphere volume','haze box','mist volume','fog volume']):
  o.hide_render=True
 if o.type=='MESH' and any(k in o.name for k in ('S89 | living kitchen divider','S95 | excavated S94','S89 | north wing continuous floor')):
  for m in o.data.materials:
   if m and 'plaster' in m.name: m.diffuse_color=(.63,.53,.37,1)
cam=bpy.data.cameras.new('Matched family/kitchen camera');o=bpy.data.objects.new('Matched family/kitchen camera',cam);s.collection.objects.link(o)
o.location=(16.3,48.99,30.77);p=Vector((19.81,50.85,30.23))
o.rotation_euler=(p-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=32;cam.clip_start=.055;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=960;s.render.resolution_y=700;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=dest
sh=s.display.shading;sh.color_type='MATERIAL';sh.light='STUDIO';sh.studio_light='paint.sl';sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='BOTH';sh.cavity_ridge_factor=1;sh.curvature_ridge_factor=1.15;sh.cavity_valley_factor=1.2;sh.background_type='WORLD';s.display.render_aa='16'
bpy.ops.render.render(write_still=True)
