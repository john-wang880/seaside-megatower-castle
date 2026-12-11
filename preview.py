import bpy,sys,json
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[-2]);name=sys.argv[-1]
g=json.loads((P/'qa.json').read_text())['placement']
focus=Vector((sum(q['center'][0] for q in g)/3,sum(q['center'][1] for q in g)/3,sum(sum(q['ends']) for q in g)/6))
s=bpy.context.scene
keep=bpy.data.collections.new("Temporary evidence cutaway");s.collection.children.link(keep)
for co in list(s.collection.children):
 if co!=keep:s.collection.children.unlink(co)
terrain=next(o for o in bpy.data.objects if "western headland with solid rock shore" in o.name)
keep.objects.link(terrain)
cover=bpy.data.materials.new("Temporary evidence turf");cover.diffuse_color=(.265,.328,.184,1)
terrain.data.materials.clear();terrain.data.materials.append(cover)
for c in bpy.data.collections:
 if c.name.startswith(('S276 |','S298 |')):
  for o in c.objects:
   keep.objects.link(o)
cam=bpy.data.objects.new("Temporary evidence camera",bpy.data.cameras.new("Temporary evidence lens"));keep.objects.link(cam);s.camera=cam
cam.location=focus+Vector((3,-30,23))
cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=28;cam.data.clip_end=1800
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1280;s.render.resolution_y=900;s.render.resolution_percentage=100
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.30;sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.25;sh.curvature_valley_factor=1.2;sh.show_shadows=True;sh.show_specular_highlight=False;sh.background_type='WORLD'
s.render.image_settings.file_format='PNG';s.render.filepath=str(P/name)
bpy.ops.render.render(write_still=True)
