"""Fixed camera showing the sheltered shoulder and retained neighboring vegetation."""
import bpy,sys
from mathutils import Vector
sc=bpy.context.scene
dest=sys.argv[sys.argv.index('--')+1]
terra=bpy.data.objects['V002 | western headland with solid rock shore']
keep=('S193 | ','S199 | ','S222 | ','S226 | ','S258 | ','S59 | ','S60 | ')
for o in sc.objects:
 if o.type not in ('MESH','CURVE','FONT','VOLUME'):continue
 if o!=terra and not o.name.startswith(keep):o.hide_render=True
 if o==terra:continue
 if o.name.startswith(keep[:4]):
  if o.name.startswith(('S193 | ','S226 | ')):
   for m in o.data.materials:
    if m and ('bark' in m.name.lower() or 'wood' in m.name.lower()):m.diffuse_color=(.24,.17,.10,1)
for i,m in enumerate(terra.data.materials):
 if i==0:m.diffuse_color=(.30,.39,.23,1)
 elif i in (1,2):m.diffuse_color=(.35,.40,.36,1)
cam=bpy.data.cameras.new('Matched south shoulder');ob=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(ob)
t=Vector((-118,-106,13.6));ob.location=(-173,-156,43)
ob.rotation_euler=(t-ob.location).to_track_quat('-Z','Y').to_euler()
cam.type='ORTHO';cam.ortho_scale=60;cam.clip_end=350;sc.camera=ob
sc.render.engine='BLENDER_WORKBENCH';d=sc.display.shading;d.light='STUDIO'
d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.cavity_ridge_factor=.9;d.cavity_valley_factor=1.15;d.curvature_ridge_factor=.9;d.curvature_valley_factor=1.15;d.show_object_outline=False
sc.use_nodes=False;sc.render.resolution_x=1024;sc.render.resolution_y=690;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.filepath=dest
bpy.ops.render.render(write_still=True)
