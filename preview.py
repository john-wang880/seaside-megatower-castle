import bpy,sys
from mathutils import Vector
s=bpy.context.scene
for o in s.objects:
 n=o.name
 o.hide_render=not (n.startswith(('S200 |','S255 |')) or n.startswith(('S90 | north ','S90 | window ','S90 | upper hall limestone floor')))
 if not o.hide_render and o.type=='MESH':
  poly=o.data.polygons
  if len(poly):
   mat=o.data.materials[poly[0].material_index] if len(o.data.materials)>poly[0].material_index else None
   if mat: o.color=mat.diffuse_color
data=bpy.data.cameras.new('Preview camera'); c=bpy.data.objects.new('Preview camera',data);s.collection.objects.link(c)
c.location=(31.55,53.8,43.25)
c.rotation_euler=(Vector((33,60.52,41.9))-c.location).to_track_quat('-Z','Y').to_euler()
data.type='ORTHO';data.ortho_scale=14.4;s.camera=c
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='STUDIO';sh.studiolight_rotate_z=.35;sh.color_type='OBJECT';sh.show_shadows=True
sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.1;sh.curvature_valley_factor=1.05
sh.show_specular_highlight=True;sh.background_type='WORLD';s.world.color=(.105,.142,.18)
s.render.film_transparent=False
s.render.resolution_x=1320;s.render.resolution_y=520;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=sys.argv[-1]
bpy.ops.render.render(write_still=True)
