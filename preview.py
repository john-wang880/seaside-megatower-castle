"""Matched landform cutaway; no settings or material substitutions are saved."""
import bpy,sys
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
for o in list(s.objects):
 if o.type!='MESH':o.hide_render=True;continue
 if o.hide_render:continue
 b=[o.matrix_world@Vector(v) for v in o.bound_box]
 z=((min(v[i] for v in b),max(v[i] for v in b)) for i in range(3))
 if any(hi<l or lo>h for (lo,hi),(l,h) in zip(z,[(-251,-183),(-6,76),(0,55)])):o.hide_render=True
for o in s.objects:
 if o.type=='MESH' and o.name.startswith('S88 | tree'):
  for m in o.data.materials:
   if m:m.diffuse_color=(.143,.240,.132,1) if o.name.endswith('needles') else (.264,.172,.092,1)
 if o.name=='V002 | western headland with solid rock shore':
  for m in o.data.materials:
   if m and not m.name.startswith('S286') and m.diffuse_color[0]>.7:
    m.diffuse_color=(.31,.302,.251,1) if 'meadow' not in m.name.lower() else (.303,.322,.193,1)
 if o.name.startswith(('Distant ocean to the horizon','Open sea |')):
  for m in o.data.materials:
   if m:m.diffuse_color=(.075,.255,.309,1)
d=bpy.data.cameras.new('Matched western shoulder view');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o)
o.location=(-272,-2,55)
o.rotation_euler=(Vector((-220,33,28))-o.location).to_track_quat('-Z','Y').to_euler()
d.type='ORTHO';d.ortho_scale=75;d.clip_start=.2;d.clip_end=170;s.camera=o
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1090;s.render.resolution_y=730;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=out
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='BOTH'
bpy.ops.render.render(write_still=True)
