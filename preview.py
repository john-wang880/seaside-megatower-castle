"""Matched coastal views; no preview changes are saved back into the .blend."""
import bpy,sys
from mathutils import Vector
sc=bpy.context.scene
p=sys.argv[sys.argv.index('--')+1]
target=Vector((-263,41,11.2))
pos=Vector((-345,7,49))
cam=bpy.data.cameras.new('Preview');ob=bpy.data.objects.new('Preview',cam);sc.collection.objects.link(ob)
ob.location=pos;ob.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler()
cam.type='ORTHO';cam.ortho_scale=75;cam.clip_end=350;sc.camera=ob
o=bpy.data.objects['V002 | western headland with solid rock shore']
for x in sc.objects:
 if x!=o and x.type in ('MESH','CURVE','SURFACE','FONT','VOLUME') and not x.name.startswith('Open sea |'):
  x.hide_render=True
for m,c in zip(o.data.materials,[(.31,.39,.24),(.49,.48,.43),(.25,.29,.28),(.54,.48,.36),(.56,.50,.37),(.40,.38,.30),(.42,.43,.38),(.47,.48,.41),(.45,.44,.33),(.51,.51,.43),(.52,.53,.48),(.35,.38,.32),(.44,.46,.39),(.50,.46,.36),(.41,.44,.42),(.27,.31,.31)]):
 m.diffuse_color=(*c,1)
water=next(x for x in sc.objects if x.name.startswith('Open sea |'))
for m in water.data.materials:
 if m: m.diffuse_color=(.16,.32,.43,1)
# Use a continuous vertex palette to approximate the rock exposure in Workbench.
from mathutils import Color
m=o.data
aa=m.attributes.get('S260_marine_terrace_exposure')
col=m.color_attributes.new(name='Preview base and exposure',type='FLOAT_COLOR',domain='CORNER')
for f in m.polygons:
 mat=m.materials[f.material_index]
 c=mat.diffuse_color
 if mat.name.startswith('S260 | Marine terrace over '):
  src=next((m for m in m.materials if m.name==mat.name.split('over ',1)[1].rsplit('.001',1)[0]),None)
  if src: c=src.diffuse_color
 for i in f.loop_indices:
  a=aa.data[m.loops[i].vertex_index].value*.83 if aa else 0
  col.data[i].color=tuple(v*(1-a)+q*a for v,q in zip(c,(.38,.42,.43,1)))
m.color_attributes.active_color=col
wm=water.data
wc=wm.color_attributes.new(name='Preview coastal water',type='FLOAT_COLOR',domain='POINT')
for c in wc.data:c.color=(.16,.32,.43,1)
wm.color_attributes.active_color=wc
sc.render.engine='BLENDER_WORKBENCH';d=sc.display.shading
d.light='STUDIO';d.studiolight_rotate_z=.7;d.color_type='VERTEX';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.cavity_ridge_factor=1.15;d.cavity_valley_factor=1.25;d.curvature_ridge_factor=1.15;d.curvature_valley_factor=1.35;d.show_object_outline=False;d.background_type='WORLD'
sc.world.color=(.13,.19,.24)
sc.use_nodes=False
sc.render.resolution_x=1056;sc.render.resolution_y=684;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.filepath=p
bpy.ops.render.render(write_still=True)

