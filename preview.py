"""Matching room cutaway preview, no scene edits are saved."""
import bpy,sys
from mathutils import Vector
s=bpy.context.scene; target=sys.argv[sys.argv.index('--')+1]
keep=('S91 | watch floor','S91 | watch south wall','S91 | relief west wall','S91 | relief berth','S91 | berth leg','S91 | ceiling bearing beam','S291 |')
for o in list(s.objects):
 o.hide_render=not o.name.startswith(keep)
 if o.name.startswith('S91 | ceiling bearing beam') and o.name!='S91 | ceiling bearing beam':o.hide_render=True
 if o.name=='S91 | watch floor':
  # Replace the full room floor only for the cutaway framing.
  o.hide_render=True
  bpy.ops.mesh.primitive_cube_add(size=1,location=(31.29,53.1,45.69))
  n=bpy.context.object;n.scale=(4.44,3.20,.22)
  if len(o.data.materials):n.data.materials.append(o.data.materials[0])
 if o.name in ('S91 | watch south wall','S91 | relief west wall'):
  o.hide_render=True
  b=[o.matrix_world@Vector(x) for x in o.bound_box]
  x0,x1=min(v.x for v in b),max(v.x for v in b);y0,y1=min(v.y for v in b),max(v.y for v in b)
  if 'west' in o.name:y0,y1=51.58,54.67
  else:x0,x1=29.06,33.56
  bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,47.22))
  n=bpy.context.object;n.scale=(x1-x0,y1-y0,2.84)
  if len(o.data.materials):n.data.materials.append(o.data.materials[0])
bpy.ops.object.camera_add(location=(36.0,62.0,51.8));o=bpy.context.object;o.rotation_euler=(Vector((31.3,53.06,47.67))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=7.35;s.camera=o
s.render.engine='BLENDER_WORKBENCH';d=s.display.shading
d.light='STUDIO';d.studio_light='paint.sl';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.curvature_ridge_factor=1.15;d.curvature_valley_factor=1.03
d.background_type='WORLD'
if not s.world:s.world=bpy.data.worlds.new('Preview')
s.world.color=(.075,.079,.088)
s.render.resolution_x=1400;s.render.resolution_y=1020;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=target
bpy.ops.render.render(write_still=True)
