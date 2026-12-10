"""Matching guest-study cutaways; all preview-only visibility is discarded."""
import bpy,sys
from mathutils import Vector
s=bpy.context.scene
keep=('S89 | guest study','S155 |','S179 | Continuous','S179 | West','S115 | west','S293 |')
for o in list(s.objects):o.hide_render=not o.name.startswith(keep)
floor=s.objects['S89 | guest bedroom and study floor border']
def cut(name,center,size,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.name=name;o.scale=size;o.data.materials.append(mat);return o
def m(name,col):
 p=bpy.data.materials.new(name);p.diffuse_color=(*col,1);return p
cut('cutaway only | room floor',(21.86,67.58,28.94),(3.72,3.79,.12),m('limed stone floor',(.34,.33,.272)))
a=m('cutaway limestone plaster',(.56,.516,.424))
cut('cutaway only | short west wall',(19.97,68.20,30.22),(.12,2.57,2.44),a)
cut('cutaway only | rear wall',(21.02,69.575,30.22),(2.25,.104,2.44),a)
bpy.ops.object.camera_add(location=(25.5,64.8,31.54));o=bpy.context.object
o.rotation_euler=(Vector((21.35,67.75,29.99))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=4.6;s.camera=o
s.render.engine='BLENDER_WORKBENCH';d=s.display.shading
d.light='STUDIO';d.studio_light='paint.sl';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.curvature_ridge_factor=1.02;d.curvature_valley_factor=1.0
d.background_type='WORLD'
if not s.world:s.world=bpy.data.worlds.new('Preview')
s.world.color=(.07,.078,.095)
s.render.resolution_x=1400;s.render.resolution_y=1040;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
