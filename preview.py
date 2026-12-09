"""Matched watch-room cutaway; presentation-only camera and lighting."""
import bpy,sys
from mathutils import Vector
sc=bpy.context.scene
dest=sys.argv[sys.argv.index('--')+1]
pick=('S91 | watch floor','S91 | upper landing','S91 | watch south wall','S91 | duty','S91 | equipment locker','S91 | locker','S91 | relief partition','S91 | relief door lintel','S128 | floor-founded','S198 | Bay','S259 | ')
for o in sc.objects:
 if o.type in ('LIGHT','MESH','CURVE','FONT','VOLUME') and (not o.name.startswith(pick) or o.name == "S91 | upper landing ceiling"):o.hide_render=True
cam=bpy.data.cameras.new('Watch routes matched view');o=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(o);sc.camera=o
o.location=(44.7,63.9,54.65)
o.rotation_euler=(Vector((36.9,56.45,46.20))-o.location).to_track_quat('-Z','Y').to_euler()
cam.type='ORTHO';cam.ortho_scale=10.8
sc.world=bpy.data.worlds.new('Preview world');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.20
def area(n,p,t,power,color,sz):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=sz
 o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cool sky',(39,63,54),(37,56,46),1300,(.74,.86,1),6)
area('Warm fill',(32,53,51),(37,57,46),650,(1,.83,.61),4)
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True
sc.render.resolution_x=962;sc.render.resolution_y=650;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.filepath=dest
bpy.ops.render.render(write_still=True)
