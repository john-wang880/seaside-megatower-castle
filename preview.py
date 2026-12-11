import bpy,sys
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[-2]);name=sys.argv[-1]
s=bpy.context.scene
keep=bpy.data.collections.new('Temporary coastal proof view');s.collection.children.link(keep)
for col in list(s.collection.children):
 if col!=keep:s.collection.children.unlink(col)
names=['V010 | headland with local stair-edge clearance','V008 | coastal rock blades locally excavated for approach','Open sea | rippled three-dimensional water surface','Broken coastal surf and fine windblown foam trails']
def material(label,col):
 m=bpy.data.materials.new('Evidence '+label);m.diffuse_color=(*col,1);return m
land=[material('slate',(.258,.277,.269)),material('escarpment',(.365,.353,.29)),material('fan',(.311,.312,.249))]
for o in bpy.data.objects:
 if o.name in names or o.name.startswith('S300 |'):
  keep.objects.link(o);o.hide_render=False
  if o.name==names[0]:
   for i,x in enumerate(land):o.data.materials[i]=x
  if o.name==names[1]:o.data.materials[0]=material('rock',(.27,.31,.316))
  if o.name==names[2]:o.data.materials[0]=material('sea',(.090,.259,.297))
  if o.name==names[3]:
   for i in range(len(o.data.materials)):o.data.materials[i]=material('foam',(.38,.56,.56))
cam=bpy.data.objects.new('Temporary coastal camera',bpy.data.cameras.new('Temporary coastal lens'));keep.objects.link(cam);s.camera=cam
cam.location=(126,-52,27)
cam.rotation_euler=(Vector((95.6,-23.,3.2))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=35.
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=100
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.6;sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1.2;sh.curvature_valley_factor=1.07;sh.show_shadows=True;sh.show_specular_highlight=True;sh.background_type='WORLD'
s.render.image_settings.file_format='PNG';s.render.filepath=str(P/name)
bpy.ops.render.render(write_still=True)
