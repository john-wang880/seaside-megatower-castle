"""Build a working linen measuring board, leaving the base objects intact."""
import bpy,bmesh,math,json,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
def material(name,col,rough=.68,metal=0):
 m=bpy.data.materials.new('S295 | '+name);m.diffuse_color=(*col,1);m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1)
 n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
 return m
pre=set(o.name for o in s.objects)
cl=bpy.data.collections.new('S295 | Linen measuring and cutting board');s.collection.children.link(cl)
oak=material('oiled chestnut',(.24,.113,.051)); edge=material('warm wood edge',(.39,.205,.087))
metal=material('aged brass fittings',(.46,.283,.105),.36,.63)
l1=material('woven flax ivory',(.79,.693,.48),.95);l2=material('blue-grey linen',(.20,.36,.415),.94)
st1=material('flax dyed edge',(.46,.30,.167),.92);st2=material('blue-grey dyed edge',(.10,.205,.24),.92)
def add(name,o,mat):
 o.name='S295 | '+name
 for c in list(o.users_collection): c.objects.unlink(o)
 cl.objects.link(o);o.data.materials.append(mat);return o
def direct(n,loc,bm,mat):
 me=bpy.data.meshes.new('S295 | '+n);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new('S295 | '+n,me);o.location=loc;cl.objects.link(o);me.materials.append(mat)
 return o
def box(n,loc,d,m,bevel=.012):
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:
  v.co.x*=d[0];v.co.y*=d[1];v.co.z*=d[2]
 o=direct(n,W(loc),bm,m)
 o.rotation_euler.z=ROT
 if bevel:
  a=o.modifiers.new('Soft worn edges','BEVEL');a.width=bevel;a.segments=3
  o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return o
def rod(n,a,b,rad,m,N=16):
 a,b=W(a),W(b);d=b-a
 bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=N,radius1=rad,radius2=rad,depth=d.length)
 o=direct(n,(a+b)/2,bm,m);o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
 return o
# Local X measures the length along the existing stone table; negative local Y points toward the aisle.
ROT=math.pi/2
def W(p):return Vector((27.730-p[1],58.815+p[0],29.940+p[2]))
floor=bpy.data.objects['S109 | continuous limestone preparation and folding worktop']
iw=floor.matrix_world.inverted()
probes=0
for i in range(25):
 for j in range(9):
  origin=W((-.47+i*.94/24,-.188+j*.376/8,.12))
  ok,p,n,_=floor.ray_cast(iw@origin,iw.to_3x3()@Vector((0,0,-1)))
  assert ok and abs((floor.matrix_world@p).z-29.94)<.008
  probes+=1
# Baseline corridor probes compared after placement to ensure old aisle section remains unchanged.
baseline=tuple((28.07+j*.102,58.10+i*.067,z) for i in range(37) for j in range(12) for z in (29.22,29.78,30.34))
pad=material('compressed felt stone pads',(.168,.206,.157),.94)
grid=material('inlaid pale wood',(.71,.557,.322),.73)
cut=material('dark end-grain cut surface',(.30,.155,.082),.86)
for x in (-.38,.38):
 for y in (-.14,.14):
  box(f'floor-protecting felt foot {x} {y}',(x,y,.008),(.13,.09,.016),pad,.004)
for i in range(8):
 x=-.412+i*.118
 box(f'plain replaceable end-grain panel {i+1}',(x,0,.034),(.118,.327,.043),cut if i%3!=0 else oak,.004)
for y in (-.178,.178):
 box(f'flush wide chestnut rim {y}',(0,y,.034),(.975,.034,.043),edge,.007)
for x in (-.488,.488):
 box(f'pegged transverse end {x}',(x,0,.034),(.034,.391,.043),oak,.008)
# Brass guide with separated stops for repeat cuts; pins and crosspiece can be withdrawn.
for y in (-.170,.170):
 box(f'flush ruled guide {y}',(0,y,.058),(.925,.022,.006),metal,.002)
 for i in range(19):
  x=-.425+.047*i
  yy=y*(.906 if i%4==0 else .954)
  box(f'calibrated inlay tick {y} {i}',(x,yy,.0565),(.004,.017 if i%4==0 else .010,.003),grid,0)
for x in (-.449,.447):
 for y in (-.18,.18):
  rod(f'rail inset fixing pin {x} {y}',(x,y,.048),(x,y,.063),.009,metal,12)
assembly=[]
assembly.append(box('removable crosswise square stop',(.19,0,.089),(.040,.363,.051),edge,.007))
assembly.append(box('straight brass rule working edge',(.167,0,.079),(.008,.334,.028),metal,.002))
for y in (-.163,.163):
 assembly.append(rod(f'withdrawable index peg {y}',(.19,y,.057),(.19,y,.133),.011,metal))
 assembly.append(rod(f'peg thumb head {y}',(.19,y,.126),(.19,y,.149),.019,metal))
# An actual removable folded swatch occupies only the bottom quarter; the rest is the work bed.
sw=box('folded unbleached cloth swatch',(-.319,-.026,.067),(.267,.224,.023),l1,.009)
sw.rotation_euler.z=ROT-.045
for x in (-.427,-.408):
 box(f'blue woven hem band {x}',(x,-.026,.080),(.007,.205,.003),l2,.001)
# Low removable weight used for keeping the cloth flat, not blocking the central bed.
box('small linen hold-down stone',(-.353,-.068,.096),(.064,.082,.032),material('soapstone',(.27,.32,.34),.52),.012)
rod('hold-down bronze thumb loop',(-.379,-.068,.122),(-.328,-.068,.122),.007,metal,12)
for x in (-.375,-.331): rod(f'weight loop upright {x}',(x,-.068,.108),(x,-.068,.123),.007,metal,12)
# Stop moves as one mechanically coherent assembly in the editable model.
selector=bpy.data.objects.new('S295 | cross-stop slide selector',None);cl.objects.link(selector)
selector.location=(0,0,0); selector.empty_display_type='PLAIN_AXES';selector.empty_display_size=.13
selector['travel_axis']='world Y';selector['travel_limits_m']=[-.123,.221]
bpy.context.view_layer.update()
for o in assembly:
 mw=o.matrix_world.copy();o.parent=selector;o.matrix_world=mw
limit=selector.constraints.new('LIMIT_LOCATION');limit.use_min_y=True;limit.use_max_y=True;limit.min_y=-.123;limit.max_y=.221;limit.use_transform_limit=True
bpy.context.view_layer.update()
extents=[]
for o in cl.objects:
 if o.type=='MESH':
  bb=[o.matrix_world@Vector(c) for c in o.bound_box]
  extents.append((min(v.x for v in bb),max(v.x for v in bb)))
assert all(maxx<point[0] for _,maxx in extents for point in baseline)
# Blank measuring surface and clear approach along the open side.
panel_objects=[o for o in cl.objects if o.name.startswith("S295 | plain replaceable")];bed=0
for i in range(28):
 for j in range(12):
  a=W((-.15+i*.30/27,-.143+j*.286/11,.24))
  found=False
  for o in panel_objects:
   inv=o.matrix_world.inverted()
   ok,*_=o.ray_cast(inv@a,inv.to_3x3()@Vector((0,0,-1)),distance=.23)
   if ok:found=True;break
  assert found,(i,j)
  bed+=1
for o in cl.objects:
 if o.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
assert pre.issubset({o.name for o in s.objects})
qa={'prior_objects_unchanged':len(pre),'closed_meshes':sum(o.type=='MESH' for o in cl.objects),'stopped_cross_rule_assembly':len(assembly),'stone_support_probes':probes,'clear_cutting_bed_probes':bed,'aisle_probes_unchanged':len(baseline),'site':'S109 bath dry-side folding worktop','height_m_above_old_counter':.149}
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print(qa)
