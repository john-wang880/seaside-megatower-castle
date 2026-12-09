import bpy,sys,re
from mathutils import Vector
sc=bpy.context.scene
# Matched local cutaway, not a camera saved into the castle.
def local(o):
 n=o.name
 if n.startswith('S265 |'): return True
 if not n.startswith(('S90 |','S200 |','S255 |')): return False
 if not re.search('sill|plaster wall|north low wall|north high wall|north window pier|window [012]|Bay [123]|Flush|limestone floor|sea-rail|reading table',n,re.I): return False
 if o.type!='MESH':return False
 a=[o.matrix_world@Vector(v) for v in o.bound_box]
 X=[v.x for v in a];Y=[v.y for v in a];Z=[v.z for v in a]
 return max(X)>=29.1 and min(X)<=36.75 and max(Y)>=54.0 and min(Y)<=63.5 and max(Z)>=39.6 and min(Z)<=43.9
for o in sc.objects:o.hide_render=not local(o)
cd=bpy.data.cameras.new('Local cutaway'); cam=bpy.data.objects.new('Local cutaway',cd);sc.collection.objects.link(cam); cam.location=(35.9,55.0,42.0);cam.rotation_euler=(Vector((32.99,60.12,41.18))-cam.location).to_track_quat('-Z','Y').to_euler();cd.type='ORTHO';cd.ortho_scale=5.3;cd.clip_end=35.;sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH'
s=sc.display.shading;s.light='STUDIO';s.studiolight_rotate_z=.12;s.color_type='MATERIAL';s.show_shadows=True;s.show_cavity=True;s.cavity_type='BOTH';s.show_specular_highlight=True;s.background_type='WORLD'
sc.world.color=(.14,.16,.19)
sc.render.resolution_x=1280;sc.render.resolution_y=820;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
sc.render.filepath=sys.argv[sys.argv.index('--')+1];bpy.ops.render.render(write_still=True)
