import bpy,sys,math
from mathutils import Vector
s=bpy.context.scene
out=sys.argv[sys.argv.index('--')+1]
for o in s.objects:
 if o.type=='VOLUME' or any(k in o.name.lower() for k in ['atmosphere volume','haze box','mist volume','fog volume']):
  o.hide_render=True
 if o.type=='MESH' and ('V002 | western headland with' in o.name):
  for m in o.data.materials:
   if m and 'Meadow' in m.name: m.diffuse_color=(.19,.28,.125,1)
 if o.type=='MESH' and 'Open sea | rippled' in o.name:
  for m in o.data.materials:
   if m: m.diffuse_color=(.095,.28,.33,1)
 if 'S175' in o.name and 'water surface' in o.name:
  for m in o.data.materials:
   if m: m.diffuse_color=(.07,.38,.40,1)
 if 'S175' in o.name and 'water surface' not in o.name:
  for m in o.data.materials:
   if m: m.diffuse_color=(.12,.165,.18,1)
cam=bpy.data.cameras.new('Matched overlook camera');o=bpy.data.objects.new('Matched overlook camera',cam);s.collection.objects.link(o)
o.location=(-119,-175,22);p=Vector((-145.8,-164.9,2.9))
o.rotation_euler=(p-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=38; s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1056;s.render.resolution_y=736;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.color_type='MATERIAL';sh.light='STUDIO';sh.studio_light='paint.sl';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.cavity_ridge_factor=1.1;sh.curvature_ridge_factor=1.25;sh.cavity_valley_factor=1.1;sh.background_type='WORLD'
s.display.render_aa='16'
bpy.ops.render.render(write_still=True)
