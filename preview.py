"""Matched proof images from the same position near the western entrance."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[-2]); S=bpy.context.scene
C=bpy.data.collections.new('Temporary passage evidence');S.collection.children.link(C)
for c in list(S.collection.children):
 if c!=C:S.collection.children.unlink(c)
def tint(o,col):
 m=bpy.data.materials.new('Temporary evidence tint');m.diffuse_color=(*col,1)
 for i in range(len(o.data.materials)):o.data.materials[i]=m
for o in bpy.data.objects:
 if o.name.startswith(('S301 |','V007 |','V020 candidate | west portal')):
  C.objects.link(o);o.hide_render=False
  if o.name.startswith('V007 | western'):tint(o,(.33,.381,.413))
  if o.name.startswith('V007 | continuous'):tint(o,(.39,.372,.314))
cam=bpy.data.objects.new('Temporary passage camera',bpy.data.cameras.new('Temporary passage lens'));C.objects.link(cam);S.camera=cam
cam.location=(-72.2,37.78,28.75)
cam.rotation_euler=(Vector((-60,38.13,29.3))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=19;cam.data.clip_start=.06;cam.data.clip_end=140
S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=1200;S.render.resolution_y=900;S.render.resolution_percentage=100
sh=S.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.26;sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.15;sh.curvature_valley_factor=1.0;sh.show_shadows=False;sh.show_specular_highlight=True;sh.background_type='WORLD'
S.render.image_settings.file_format='PNG';S.render.filepath=str(P/sys.argv[-1]);bpy.ops.render.render(write_still=True)
