"""S283: wall-hinged sorting ledge in the pantry passing pocket."""
import sys,math,json
from pathlib import Path
import bpy,bmesh
from mathutils import Vector,Matrix
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;tag='S283 | Pantry loading pocket folding ledge'
def bbox(o):
 v=[o.matrix_world@Vector(p) for p in o.bound_box]
 return [[min(p[i] for p in v),max(p[i] for p in v)] for i in range(3)]
def stamp(o):return (o.data.as_pointer() if o.data else 0,tuple(tuple(r) for r in o.matrix_world),o.hide_render)
old={o.name:stamp(o) for o in s.objects}
def rays(qs):
 dg=bpy.context.evaluated_depsgraph_get();ans=[]
 for v,d,l in qs:
  h,p,n,i,o,m=s.ray_cast(dg,Vector(v),Vector(d),distance=l)
  ans.append((o.name,tuple(round(x,5) for x in p)) if h else None)
 return ans
route=[((21.36+i*.067,38.6+j*.112,30.27),(0,0,-1),1.5) for i in range(15) for j in range(31)]
cross=[((21.35,38.65+j*.081,z),(1,0,0),1.04) for j in range(43) for z in (29.2,29.6,29.9,30.21,30.52,30.85,31.1)]
baseline=rays(route+cross)
c=bpy.data.collections.new(tag);s.collection.children.link(c)
def mat(n,rgb):
 m=bpy.data.materials.new(tag+' | '+n);m.diffuse_color=(*rgb,1);return m
def poly(name1,v,f,m=None):
 mesh=bpy.data.meshes.new(name1);mesh.from_pydata(v,[],f)
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-8,name1
 bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new(tag+' | '+name1,mesh);c.objects.link(o)
 if m:mesh.materials.append(m)
 return o
def prism(n,profile,y0,y1,m=None):
 k=len(profile)
 v=[(x,y,z) for y in (y0,y1) for x,z in profile]
 f=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
 return poly(n,v,f,m)
def cube(n,x0,x1,y0,y1,z0,z1,m):
 return prism(n,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m)

stone=mat('pale ashlar mount',(.61,.49,.33));oak=mat('whitened waxed oak',(.50,.28,.13));edge=mat('smoked oak frame',(.235,.112,.05));br=mat('antiqued bronze',(.49,.285,.115));tile=mat('muted lagoon inlay',(.057,.27,.245))
for m in (stone,oak,edge,br,tile):
 m.use_nodes=True;node=m.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=m.diffuse_color
 node.inputs['Roughness'].default_value=.42 if m in (br,tile) else .61
 if m==br:node.inputs['Metallic'].default_value=.72
def hinge(n,loc,objs,axis):
 e=bpy.data.objects.new(tag+' | '+n,None);c.objects.link(e);e.location=loc;e.empty_display_size=.1
 bpy.context.view_layer.update()
 for o in objs:o.parent=e;o.matrix_parent_inverse=e.matrix_world.inverted()
 e['rotate_axis']=axis
 return e
def pin(y):
 arr=[]
 for j in range(20):
  a=j*math.tau/20;arr.append((23.823+.024*math.cos(a),29.877+.024*math.sin(a)))
 return prism('bronze hinge barrel',arr,y-.07,y+.07,br)
fixed=[];flap=[];props=[]
for y in (39.64,40.83):
 fixed.append(cube('oak rail saddle',23.805,23.883,y-.09,y+.09,29.846,29.954,edge))
 fixed.append(pin(y))
flap.append(cube('full oak loading deck',23.28,23.812,39.535,40.935,29.889,29.944,oak))
flap.append(cube('deep rounded front edge',23.272,23.331,39.535,40.935,29.88,29.944,edge))
flap.append(cube('flush lagoon border',23.316,23.339,39.569,40.901,29.943,29.946,tile))
for y in (39.595,40.875):
 flap.append(cube('end grain edge',23.30,23.813,y-.012,y+.012,29.94,29.945,edge))
f=hinge('Folding deck pivot; Y 0 open or -90 folded',(23.823,40.235,29.877),flap,'Y')
for y,sg in ((39.68,-1),(40.79,1)):
 fixed.append(cube('stone bearing pad',23.816,23.899,y-.07,y+.07,29.522,29.858,stone))
 tri=prism('turned support leaf',[(23.819,29.568),(23.819,29.884),(23.348,29.884),(23.348,29.84),(23.443,29.794)],y-.034,y+.034,edge)
 cap=cube('bronze wear shoe',23.347,23.814,y-.037,y+.037,29.869,29.889,br)
 props.append((hinge('Swing support pivot; Z 0 deployed',(23.865,y,29.78),[tri,cap],'Z'),sg))
bpy.context.view_layer.update()
assert all(stamp(s.objects[n])==p for n,p in old.items())
assert rays(route+cross)==baseline
assert max(bbox(o)[0][1] for o in c.objects if o.type=='MESH')<23.902
assert min(bbox(o)[0][0] for o in c.objects if o.type=='MESH')>23.26
pocket=[((22.59+i*.056,39.54+j*.092,30.96),(0,0,-1),2.2) for i in range(11) for j in range(16)]
open_floor=rays(pocket)
assert all(x and x[1][2]<29.04 for x in open_floor)
top=rays([((23.36+i*.05,39.61+j*.098,30.1),(0,0,-1),.4) for i in range(9) for j in range(13)])
assert all(x and x[0].startswith(tag) and abs(x[1][2]-29.944)<.004 for x in top)
f.rotation_euler.y=-math.pi/2
for e,sg in props:e.rotation_euler.z=sg*math.pi/2
bpy.context.view_layer.update()
assert min(bbox(o)[0][0] for o in flap)>23.74
assert max(bbox(o)[0][1] for o in flap)<min(bbox(o)[0][0] for e,sg in props for o in e.children)
assert rays(route+cross+pocket)==baseline+open_floor
f.rotation_euler.y=0
for e,sg in props:e.rotation_euler.z=0;e['stow_degrees']=sg*90
f['stow_degrees']=-90
bpy.context.view_layer.update()
qa=dict(stage='S283',scene_objects_original=len(old),existing_objects_unchanged=len(old),floor_and_passage_probes_unchanged=len(route)+len(cross),pocket_open_and_folded_comparison=len(pocket),shelf_surface_probes=len(top),new_solid_meshes=len([o for o in c.objects if o.type=='MESH']),shelf_width_m=1.40,shelf_depth_m=.54,pivot_poses_checked=['open','folded'],folded_deck_and_props_separated=True,saved_pose='open')
(out/'qa.json').write_text(json.dumps(qa,sort_keys=True,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print(json.dumps(qa))
