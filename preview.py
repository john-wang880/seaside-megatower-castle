import bpy,sys
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[-2]);name=sys.argv[-1]
s=bpy.context.scene
keep=bpy.data.collections.new("Temporary evidence view");s.collection.children.link(keep)
for col in list(s.collection.children):
 if col!=keep:s.collection.children.unlink(col)
sel=["S91 | north low wall","S91 | north upper wall","S91 | north pier lining","S91 | window 1","S198 | Bay 1","S299 |"]
for o in bpy.data.objects:
 if any(o.name.startswith(z) for z in sel):
  keep.objects.link(o);o.hide_render=False
  if o.name.startswith("S299") and o.type=='EMPTY':o.rotation_euler.z=0
m=bpy.data.materials.new("Temporary sky-toned glazing")
m.diffuse_color=(.37,.59,.69,1)
glass=bpy.data.objects.get("S91 | window 1 glass")
if glass:
 glass.data.materials.clear();glass.data.materials.append(m)
cam=bpy.data.objects.new("Temporary evidence camera",bpy.data.cameras.new("Temporary evidence lens"));keep.objects.link(cam);s.camera=cam
cam.location=(34.94,56.32,48.50)
cam.rotation_euler=(Vector((35.90,60.71,47.65))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=3.67
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1000;s.render.resolution_y=900;s.render.resolution_percentage=100
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.45;sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.3;sh.curvature_valley_factor=1.1;sh.show_shadows=True;sh.show_specular_highlight=True;sh.background_type='WORLD'
s.render.image_settings.file_format='PNG';s.render.filepath=str(P/name)
bpy.ops.render.render(write_still=True)
