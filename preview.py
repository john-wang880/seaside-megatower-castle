import bpy,sys
from mathutils import Vector
from pathlib import Path
P=Path(sys.argv[-2]);s=bpy.context.scene
C=bpy.data.collections.new('Temporary margin evidence');s.collection.children.link(C)
for c in list(s.collection.children):
 if c!=C:s.collection.children.unlink(c)
def tint(o,color):
 m=bpy.data.materials.new('Temporary margin display tint');m.diffuse_color=(*color,1)
 for i in range(len(o.data.materials)):o.data.materials[i]=m
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render:continue
 n=o.name
 if n.startswith(('V002 | western headland','S88 | tree ','S88 | retained corridor wood','S98 | retained corridor needles','S302 |')) or (
 any(x in n.lower() for x in ('grass','heath','fern','gorse','rowan','boulder','outcrop','rock blades'))
 and not ('new' in n.lower() or 'tip' in n.lower())
 and -206<o.matrix_world.translation.x<-136 and -40<o.matrix_world.translation.y<15):
  if n.startswith('S88 | tree '):
   vv=[o.matrix_world@Vector(x) for x in o.bound_box]
   if min(q.x for q in vv)>-128 or max(q.x for q in vv)<-208 or min(q.y for q in vv)>28 or max(q.y for q in vv)<-39:continue
  C.objects.link(o);o.hide_render=False
  if n.startswith('V002 | western'):tint(o,(.265,.298,.195))
  if n.startswith(('S98 | retained','S88 | tree ')):
   tint(o,(.081,.173,.127) if 'needle' in n else (.179,.115,.076))
cam=bpy.data.objects.new('Temporary woodland camera',bpy.data.cameras.new('Temporary woodland lens'));C.objects.link(cam);s.camera=cam
cam.location=(-172,-54,46);cam.rotation_euler=(Vector((-167,-11.2,25.1))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=45.5
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1300;s.render.resolution_y=800;s.render.resolution_percentage=100
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.52;sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='WORLD';sh.show_shadows=True;sh.show_specular_highlight=True;sh.background_type='WORLD'
s.render.image_settings.file_format='PNG';s.render.filepath=str(P/sys.argv[-1]);bpy.ops.render.render(write_still=True)
