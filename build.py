"""S177: reversible, wall-pocket timber partition at the family/kitchen doorway."""
import bpy,bmesh,math,hashlib,json,sys
from pathlib import Path
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
T='S89 | living kitchen divider pier'
A=bpy.data.objects[T]
D=bpy.context.evaluated_depsgraph_get()
def snap():
 cache={};result={}
 for o in bpy.data.objects:
  m=o.data; mh=None
  if o.type=='MESH':
   if m.name not in cache:
    h=hashlib.sha256()
    for elems,prop,typ,n in ((m.vertices,'co','f',3),(m.loops,'vertex_index','i',1),(m.polygons,'loop_total','i',1),(m.polygons,'material_index','i',1)):
     a=array(typ,[0])*(len(elems)*n);elems.foreach_get(prop,a);h.update(a)
    h.update(repr([s.name if s else None for s in m.materials]).encode());cache[m.name]=h.hexdigest()
   mh=cache[m.name]
  result[o.name]=[o.type,[list(r) for r in o.matrix_world],o.hide_render,o.hide_viewport,o.hide_get(),sorted(c.name for c in o.users_collection),mh]
 return result
def volume(o):
 bm=bmesh.new(); bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name
 v=bm.calc_volume(signed=True);bm.free();assert v>1e-9,o.name
 return v
bpy.context.view_layer.update();original=snap()
def ray(p,v,L):
 ok,q,_,_,o,_=S.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(p),Vector(v),distance=L)
 return (o.name,q) if ok else ('',None)
def normals(me):
 b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
def box(name,x0,x1,y0,y1,z0,z1,coll,ma=None,ch=0,parent=None):
 if ch:
  f=min(ch,.23*(y1-y0),.23*(z1-z0))
  uv=[(y0+f,z0),(y1-f,z0),(y1,z0+f),(y1,z1-f),(y1-f,z1),(y0+f,z1),(y0,z1-f),(y0,z0+f)]
 else:uv=[(y0,z0),(y1,z0),(y1,z1),(y0,z1)]
 n=len(uv);verts=[(x,y,z) for x in [x0,x1] for y,z in uv]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],fs);normals(me)
 if ma:me.materials.append(ma)
 o=bpy.data.objects.new(name,me);coll.objects.link(o)
 if parent:o.parent=parent
 volume(o)
 return o
def sweep(z0=29.28,z1=31.10):
 return [(y,z) for y in [49.55+i*.10 for i in range(15)] for z in [z0,.5*(z0+z1),z1]]
assert all(not ray((19.02,y,z),(1,0,0),1.63)[0] for y,z in sweep())
guards=[(y,z) for y in (47.28,47.43,48.2,49.26) for z in (29.12,29.55,30.42,31.29,31.81)]
def flank_rays():
 return [ray((x,y,z),(d,0,0),1.3) for x,d in ((19.03,1),(20.67,-1)) for y,z in guards]
flanks=flank_rays()
v0=volume(A)
C=bpy.data.collections.new('S177 | Movable kitchen partition');S.collection.children.link(C)
cut=box('TEMP cut',19.750,19.950,47.570,49.525,29.018,31.468,C)
oldmesh=cut.data
bpy.context.view_layer.objects.active=A
M=A.modifiers.new('Carved blind pocket for sliding oak leaf','BOOLEAN');M.operation='DIFFERENCE';M.solver='EXACT';M.object=cut
bpy.ops.object.modifier_apply(modifier=M.name)
bpy.data.objects.remove(cut,do_unlink=True);bpy.data.meshes.remove(oldmesh)
removed=v0-volume(A)
assert abs(removed-(.200*(49.5-47.57)*2.45))<1e-4,removed
def material(name,color,grain=False,metal=0.0):
 m=bpy.data.materials.new('S177 | '+name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.39 if metal else .62
 if grain:
  n=m.node_tree.nodes; l=m.node_tree.links
  t=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(10,32,1.1)
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=3.5;q.inputs['Detail'].default_value=2.0
  k=n.new('ShaderNodeValToRGB');k.color_ramp.elements[0].color=(*(s*.60 for s in color),1);k.color_ramp.elements[1].color=(*(min(.95,s*1.35) for s in color),1)
  l.new(t.outputs['Generated'],v.inputs[0]);l.new(v.outputs[0],q.inputs['Vector']);l.new(q.outputs['Fac'],k.inputs['Fac']);l.new(k.outputs['Color'],p.inputs['Base Color'])
 return m
oak=material('Honey oak, hand waxed',(.38,.242,.125),True)
dark=material('Smoked oak frame',(.216,.115,.061),True)
green=material('Deep marine green painted oak',(.12,.235,.223),True)
bronze=material('Old bronze beading',(.44,.27,.105),False,.65)
iron=material('Forged dark rail',(.105,.121,.129),False,.69)
moves=bpy.data.objects.new('S177 | Sliding leaf control',None);C.objects.link(moves);moves.empty_display_size=.20
moves.location=(0,0,0)
moves['Open']=1.0
moves.id_properties_ui('Open').update(min=0.,max=1.,soft_min=0.,soft_max=1.,description='0 closed, 1 parked inside wall; 1.583 m single-axis slide')
drv=moves.driver_add('location',1).driver;drv.type='SCRIPTED';v=drv.variables.new();v.name='f';v.type='SINGLE_PROP';v.targets[0].id=moves;v.targets[0].data_path='["Open"]';drv.expression='-1.583*f'
geo=[]
def p(name,x0,x1,y0,y1,z0,z1,ma,ch=0,moving=False):
 o=box('S177 | '+name,x0,x1,y0,y1,z0,z1,C,ma,ch,moves if moving else None);geo.append(o);return o
# One opaque slab; independent frame and recessed panel faces are solid joinery, never see-through.
p('Continuous solid timber door core',19.798,19.902,49.455,51.087,29.033,31.399,oak,.020,True)
for face in (0,1):
 x0,x1=(19.782,19.800) if face==0 else (19.900,19.918)
 for i,(lo,hi) in enumerate(((49.47,49.59),(51.005,51.074))):
  p(f'Honed leaf stile {face}-{i}',x0,x1,lo,hi,29.047,31.39,dark,.035,True)
 for i,(lo,hi) in enumerate(((29.049,29.205),(29.94,30.039),(30.735,30.834),(31.249,31.387))):
  p(f'Mortised cross rail {face}-{i}',x0,x1,49.582,51.002,lo,hi,dark,.035,True)
 for i,(z0,z1) in enumerate(((29.236,29.906),(30.073,30.7),(30.866,31.218))):
  dx0,dx1=(19.789,19.799) if face==0 else (19.900,19.911)
  p(f'Raised inset panel {face}-{i}',dx0,dx1,49.617,50.981,z0,z1,[green,oak,green][i],.10,True)
  for j in range(5):
   y=49.83+.23*j
   if i==1:
    p(f'Bronze drip inlay {face}-{j}',x0,x1,y-.009,y+.009,z0+.13,z1-.13,bronze,.008,True)
 # Flat pull backs near latch side; no protrusion that can catch inside the pocket.
 p(f'Recessed pull bezel {face}',x0,x1,50.984,51.074,30.04,30.23,iron,.027,True)
 p(f'Recessed pull grip {face}',x0+(0 if face==0 else .006),x1-(.006 if face==0 else 0),51.036,51.055,30.082,30.188,bronze,.006,True)
p('Flush leading edge finger plate',19.813,19.888,51.073,51.089,30.105,30.263,iron,.024,True)
p('Lower track guide in pocket',19.766,19.780,47.645,49.48,29.019,29.103,iron,.005)
p('Upper track beside carried leaf',19.920,19.941,47.625,51.161,31.393,31.452,iron,.008)
for i,y in enumerate((49.71,50.875)):
 p(f'Upper hanger shoe {i}',19.824,19.878,y-.046,y+.046,31.391,31.434,iron,.019,True)
# Cased head, throat liners and final stop cover the original open return.
p('Fitted head above leaf',19.749,19.955,49.485,51.181,31.442,31.550,dark,.026)
p('Sill at the latch edge outside standing lane',19.78,19.92,51.151,51.187,29.01,29.075,dark,.01)
p('Deep latch-side strike lining',19.745,19.96,51.091,51.201,29.007,31.449,dark,.011)
p('West solid pocket cheek cap',19.682,19.753,49.454,49.526,29.008,31.450,dark,.011)
p('East solid pocket cheek cap',19.948,20.016,49.454,49.526,29.008,31.450,dark,.011)
for j,x in enumerate((19.653,19.986)):
 p(f'Through-head carved oak face {j}',x,x+.048,49.411,51.205,31.433,31.576,oak,.033)
 p(f'Head bronze string {j}',x-.006 if j==0 else x+.043,x+.003 if j==0 else x+.054,49.51,51.119,31.495,31.51,bronze,.005)
 for side,lo,hi in ((0,49.431,49.529),(1,51.089,51.201)):
  p(f'Case face {j}-{side}',x,x+.048,lo,hi,29.008,31.445,oak,.026)

def set_open(f):
 moves['Open']=f;moves.update_tag();bpy.context.view_layer.update()
 assert abs(moves.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation.y+1.583*f)<1e-6,(f,moves.location.y)
set_open(1.)
after_guards=flank_rays()
for (a,p0),(b,p1) in zip(flanks,after_guards):assert a==b and (p0 is None or (p0-p1).length<1e-6),(a,b,p0,p1)
# Check standing cross-section, supported floor at both rooms, no changes to service arch.
walk=[]
for i in range(17):
 y=49.55+.09*i
 for z in (29.12,29.30,29.68,30,30.3,30.75,31.1,31.25):
  assert not ray((19.03,y,z),(1,0,0),1.66)[0],(y,z,ray((19.03,y,z),(1,0,0),1.66))
  walk.append((y,z))
floors=0
for x in (19.13,19.40,19.64,19.82,20.05,20.36,20.59):
 for y in (49.58,49.81,50.1,50.35,50.6,50.81,50.99):
  o,q=ray((x,y,29.20),(0,0,-1),.4);assert q and 28.985<q.z<29.024,(x,y,o,q);floors+=1
for z in (30.13,30.35,30.60,30.82,31.0):
 for y in (51.63,51.88,52.05,52.25,52.47):
  o,q=ray((19.33,y,z),(1,0,0),1.0);assert not o,(y,z,o,q)
closing=0
for f in (i/16 for i in range(17)):
 set_open(f)
 for y in (49.50,49.64,49.90,50.14,50.45,50.67,50.95,51.056):
  for z in (29.15,29.45,29.90,30.3,30.74,31.18,31.36):
   # Rays at extreme jamb and 49.50 can catch fixed trim; only check center main lane for clear states.
   if 49.55<y<51.075 and abs(y-(51.087-1.583*f))>.038:
    hit,_=ray((19.61,y,z),(1,0,0),.36)
    assert (hit.startswith('S177') if y<51.087-1.583*f else not hit),(f,y,z,hit)
    closing+=1
# The pocket side skins and swept envelope: no moving component touches unrelated objects.
D=bpy.context.evaluated_depsgraph_get()
newmeshes={o for o in geo}
def worldbvh(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(q.vertices) for q in e.data.polygons],all_triangles=False)
means=[]
for o in S.objects:
 if o.type!='MESH' or o.hide_render or (o in newmeshes and o.parent==moves):continue
 B=[o.matrix_world@Vector(v) for v in o.bound_box]
 if all(max(p[i] for p in B)>lo and min(p[i] for p in B)<hi for i,(lo,hi) in enumerate(((19.77,19.93),(47.76,51.148),(29.026,31.439)))):
  means.append((o.name,worldbvh(o)))
checks=0
for f in (i/16 for i in range(17)):
 set_open(f)
 for g in geo:
  if g.parent!=moves:continue
  bv=worldbvh(g)
  for name,b in means:
   assert not bv.overlap(b),(f,g.name,name)
   checks+=1
set_open(1.)
changed=snap()
assert {k for k,v in original.items() if v!=changed.get(k)}=={T}
audit=dict(stage='S177',existing_objects_unchanged=len(original)-1,altered_object=T,added_closed_solids=len(geo),cavity_volume_m3=round(removed,6),unmodified_outer_skin_each_m=.05,clear_open_test_width_m=1.44,travel_m=1.583,open_crossing_rays=len(walk),unchanged_wall_face_rays=len(flanks),unchanged_sill_floor=floors,unchanged_serving_arch_rays=25,leaf_position_ray_assertions=closing,moving_component_overlap_checks=checks,same_state_fingerprint=hashlib.sha256(json.dumps(changed,sort_keys=True).encode()).hexdigest())
(out/'qa.json').write_text(json.dumps(audit,indent=2)+'\n');print(audit,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
