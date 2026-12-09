import bpy, bmesh, json, sys, math
from pathlib import Path
from mathutils import Vector
out,qp=map(Path,sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
wall=bpy.data.objects['S89 | living kitchen divider pier']
seat=[o for o in bpy.data.objects if o.name.startswith(('S89 | reading seat foot','S89 | reading seat seat'))]
assert len(seat)==3
exclude={wall.name,*[o.name for o in seat]}
def sig():
 return {o.name:(o.data.name if o.data else None,tuple(round(v,7) for row in o.matrix_world for v in row),o.hide_render) for o in bpy.data.objects if o.name not in exclude and not o.name.startswith('S273 |')}
orig=sig()
col=bpy.data.collections.new('S273 | Family kitchen serving hatch');s.collection.children.link(col)
def mat(n,c):
 m=bpy.data.materials.new('S273 | '+n);m.diffuse_color=(*c,1);return m
stone=mat('Warm cream limestone',(.62,.53,.40))
wood=mat('Blue-green oak',(.19,.32,.30))
brass=mat('Aged bronze bead',(.63,.44,.20))
def mesh(name,vs,fs,m=None):
 n='S273 | '+name
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(n,me);col.objects.link(o)
 if m:o.data.materials.append(m)
 return o
def prism(name,x0,x1,ring,m=None):
 n=len(ring);vs=[(x,y,z) for x in (x0,x1) for y,z in ring];fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 return mesh(name,vs,fs,m)
def box(name,x0,x1,y0,y1,z0,z1,m):
 return prism(name,x0,x1,[(y0,z0),(y1,z0),(y1,z1),(y0,z1)],m)
def cast(q,dep):
 x,y,z,d,dist=q
 hit,p,_,_,o,_=s.ray_cast(dep,Vector((x,y,z)),Vector(d),distance=dist)
 return (o.name,tuple(round(c,5) for c in p)) if hit else None
def batch(qs):
 dep=bpy.context.evaluated_depsgraph_get();return [cast(q,dep) for q in qs]
# Outside the revised bay: door pocket, opening, surrounding divider, kitchen aisle and pantry threshold.
g=[(19.20,y,z,(1,0,0),1.15) for y in (42.2,42.7,43.2,44.3,44.65,46.40,46.6,47.45,48.2,49.1,49.55,50.,50.5,51.0) for z in (29.22,29.48,29.78,30.10,30.35,30.76,31.15,31.36)]
g += [(x,y,30.30,(0,0,-1),1.6) for x in (21.22,21.45,21.70,21.95,22.20,22.40) for y in (38.7,39.1,39.6,40.15,40.7,41.15,41.6,42.2,42.9)]
g += [(19.25,y,z,(1,0,0),1.5) for y in (45.1,45.3,45.5,45.7,45.9,46.1) for z in (29.30,29.56,29.78,31.30,31.55)]
before=batch(g)
# Narrow flat-spanned arch with a low spring and intact stone above the crown.
cy=45.56;rad=.595;spring=30.72;rise=.295
profile=[(cy-rad,30.075),(cy+rad,30.075)]+[(cy+rad*math.cos(math.pi*j/24),spring+rise*math.sin(math.pi*j/24)) for j in range(25)]
cutter=prism('Temporary exact cut',19.61,20.10,profile)
bpy.context.view_layer.update()
m=wall.modifiers.new('S273 actual serving aperture','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=cutter
bpy.context.view_layer.objects.active=wall
bpy.ops.object.modifier_apply(modifier=m.name)
bpy.data.objects.remove(cutter,do_unlink=True)
for o in seat:o.location.x-=.46
# Recessed counter stays within the existing divider footprint plus a shallow tray shelf.
box('Single fitted serving sill',19.59,20.29,44.91,46.21,29.992,30.085,wood)
box('Bronze kitchen edge',20.262,20.29,44.927,46.193,30.084,30.098,brass)
box('Bronze family edge',19.59,19.615,44.927,46.193,30.084,30.098,brass)
for j,y in enumerate((cy-rad-.036,cy+rad+.036)):
 box(f'Dressed jamb {j+1}',19.65,20.050,y-.036,y+.036,30.075,spring,stone)
 # A dark oak band in each upright does not narrow the aperture.
 box(f'Recess bead {j+1}',19.643,20.057,y-.009,y+.009,30.12,spring-.045,wood)
for j in range(11):
 a=math.pi*j/11+.008;b=math.pi*(j+1)/11-.008
 inner=[(cy+(rad+.003)*math.cos(t),spring+(rise+.003)*math.sin(t)) for t in [a+(b-a)*k/4 for k in range(5)]]
 outer=[(cy+(rad+.088)*math.cos(t),spring+(rise+.078)*math.sin(t)) for t in [b-(b-a)*k/4 for k in range(5)]]
 prism(f'Stone arch voussoir {j+1:02}',19.636,20.064,inner+outer,stone)
bpy.context.view_layer.update()
assert sig()==orig
assert batch(g)==before,[(x,y,z) for x,y,z in zip(g,before,batch(g)) if y!=z][:8]
openq=[(x,y,z,(d,0,0),1.56) for x,d in ((19.05,1),(20.85,-1)) for y in [45.03+i*.105 for i in range(11)] for z in [30.13+j*.085 for j in range(7)]]
assert all(v is None for v in batch(openq)),[(a,b) for a,b in zip(openq,batch(openq)) if b][:8]
floor=[(x,y,29.35,(0,0,-1),.45) for x in (18.62,18.76,18.90,19.04,19.18,19.32,19.46,19.54) for y in [45.39+i*.075 for i in range(11)]]
floorhit=batch(floor);assert all(v is not None and 29.00<=v[1][2]<=29.015 for v in floorhit),[(a,b) for a,b in zip(floor,floorhit) if b is None or not 29.00<=b[1][2]<=29.015][:6]
# Walking and standing slot left by the relocated bench, tested through the hatch bay.
gap=[(18.59,y,z,(1,0,0),.98) for y in [45.39+i*.075 for i in range(11)] for z in (29.10,29.35,29.55,29.80,30.10,30.40,30.75)]
gaphit=batch(gap);assert all(v is None for v in gaphit),[(a,b) for a,b in zip(gap,gaphit) if b][:8]
worktop=[(x,y,30.19,(0,0,-1),.25) for x in (19.62,19.72,19.87,20.02,20.15,20.25) for y in (45.0,45.2,45.4,45.6,45.8,46.0,46.15)]
sl=batch(worktop);assert all(v is not None and v[0]=='S273 | Single fitted serving sill' and abs(v[1][2]-30.085)<.001 for v in sl),[(a,b) for a,b in zip(worktop,sl) if b is None or b[0]!='S273 | Single fitted serving sill']
bm=bmesh.new();bm.from_mesh(wall.data);assert all(e.is_manifold for e in bm.edges);bm.free()
q={'untouched_prior_objects':len(orig),'altered_existing_objects':sorted(exclude),'guard_probes_unchanged':len(g),'two_way_tray_aperture_probes':len(openq),'west_floor_probes':len(floor),'west_standing_slot_clear_probes':len(gap),'sill_probes':len(worktop),'clear_width_m':2*rad,'height_at_center_m':spring+rise-30.085,'seat_shift_west_m':.46,'new_closed_meshes':len(col.objects)}
qp.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
