"""S287: turn the tower bath's solid linen cabinet into usable storage."""
import bpy,bmesh,sys,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
names=['S92 | linen cabinet','S92 | linen cabinet face panel'];legacy=[s.objects[n] for n in names]
assert all(not o.hide_render and not o.hide_get() for o in legacy)
def sig(o):return (o.data.as_pointer() if o.data else None,tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_get())
old={o.name:sig(o) for o in s.objects if o.name not in names};assert len(old)==13224
def scene(rays):
 dg=bpy.context.evaluated_depsgraph_get()
 result=[]
 for P,D,L in rays:
  h,p,n,i,o,m=s.ray_cast(dg,Vector(P),Vector(D),distance=L)
  result.append((o.name,tuple(round(v,5) for v in p)) if h else None)
 return result
def ray(x,y,z,d,L):return ((x,y,z),d,L)
down=(0,0,-1);Y=(0,1,0)
route=[ray(44.62+i*.10,y,46.45,down,.70) for i in range(19) for y in (58.03,58.21,58.39,58.57,58.75,58.93,59.11)]
route.extend(ray(x,58.25+j*.12,45.89+i*.12,Y,.98) for x in (44.98,45.22,45.46,45.7,45.94) for i in range(19) for j in range(2))
route.extend(ray(46.75+i*.14,56.53+j*.105,46.45,down,.70) for i in range(12) for j in range(6))
prior=scene(route)
opening=[ray(x,57.224,z,Y,.46) for x in [47.80+i*.056 for i in range(25)] if not 48.425<=x<=48.56 for z in (46.49,46.59,46.73,46.88,47.0,47.11,47.27,47.41)]
before=scene(opening);assert sum(h and h[0] in names for h in before)==len(opening)
for o in legacy:o.hide_render=True;o.hide_set(True)
bpy.context.view_layer.update()
assert not any(h and h[0] in names for h in scene(opening))
c=bpy.data.collections.new('S287 | Tower bath linen storage');s.collection.children.link(c)
pal=[('limed ash wood',(.48,.329,.170)),('dark oiled oak',(.227,.128,.058)),('sea-green glazed timber',(.079,.269,.220)),('stone plinth',(.523,.464,.329)),('brushed bronze',(.55,.349,.10)),('undyed linen',(.688,.603,.452)),('indigo linen binding',(.139,.196,.35))]
M=[]
for name,col in pal:
 m=bpy.data.materials.new('S287 | '+name);m.use_nodes=True;m.diffuse_color=(*col,1)
 n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*col,1);n.inputs['Metallic'].default_value=.72 if len(M)==4 else 0.;n.inputs['Roughness'].default_value=.4 if len(M)==4 else .74
 M.append(m)
def prism(n,points,y1,y2,mat):
 k=len(points);v=[(x,y,z) for y in (y1,y2) for x,z in points]
 f=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.materials.append(M[mat]);d.update()
 b=bmesh.new();b.from_mesh(d);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));assert all(e.is_manifold for e in b.edges);b.to_mesh(d);b.free()
 o=bpy.data.objects.new('S287 | '+n,d);c.objects.link(o);return o
def box(n,x1,x2,y1,y2,z1,z2,k):
 return prism(n,[(x1,z1),(x2,z1),(x2,z2),(x1,z2)],y1,y2,k)
box('Continuous limestone plinth',47.700,49.300,57.321,57.85,45.800,45.927,3)
box('Cabinet floor above stone',47.716,49.284,57.347,57.85,45.927,45.973,0)
box('Solid oak back with open space in front',47.711,49.289,57.813,57.85,45.973,47.715,1)
for x1,x2 in ((47.7,47.754),(48.451,48.514),(49.247,49.3)):
 box('Full-depth oak stile %.2f'%x1,x1,x2,57.357,57.84,45.928,47.735,1)
 box('Sea-green face of stile %.2f'%x1,x1,x2,57.314,57.363,45.928,47.709,2)
 box('Raised bronze foot %.2f'%x1,x1+.009,x2-.009,57.308,57.319,45.955,46.167,4)
for z in (46.41,46.787,47.173):
 box('Continuous load-facing shelf %.3f'%z,47.754,49.247,57.382,57.821,z-.040,z,0)
 box('Ash shelf front strip %.3f'%z,47.754,49.247,57.343,57.388,z-.040,z,1)
box('Seagreen cabinet head',47.70,49.30,57.333,57.845,47.713,47.748,2)
box('Bronze header inlay',47.71,49.29,57.312,57.333,47.707,47.724,4)
for i,(x1,x2) in enumerate(((47.754,48.451),(48.514,49.247))):
 # Shallow graded crown opens below the arc; it is not a painted recess.
 a=(x1+x2)*.5;r=(x2-x1)*.5
 points=[(a+r*math.cos(math.pi*j/20),47.513+.160*math.sin(math.pi*j/20)) for j in range(21)]
 points.extend([(x1,47.717),(x2,47.717)])
 prism('Sea-green arched crown '+str(i+1),points,57.314,57.407,2)
 for x in (x1+.078,x2-.078):
  for dz in (-1,1):
   z=47.63
   prism('Diamond inlay %.3f %s'%(x,dz),[(x-.023,z),(x,z+.030*dz),(x+.023,z),(x,z+.006*dz)],57.309,57.318,4)
# A tray can be moved by its parent. Only left bay is allowed to pull out.
slide=bpy.data.objects.new('S287 | Left linen tray draw axis',None);c.objects.link(slide)
slide.empty_display_type='ARROWS';slide.empty_display_size=.11;slide['manual_travel_m']=-.25
def tray(n,x1,x2,y1,y2,z1,z2,k):
 o=box(n,x1,x2,y1,y2,z1,z2,k);o.parent=slide
 return o
for x in (47.79,48.377):
 box('Bronze-fixed linen tray runner %.2f'%x,x,x+.027,57.395,57.779,46.012,46.034,4)
tray('Left linen tray solid deck',47.786,48.407,57.383,57.785,46.035,46.064,0)
for x in (47.786,48.392):
 tray('Left linen tray open jamb %.3f'%x,x,x+.015,57.383,57.785,46.061,46.214,1)
tray('Left tray fitted back',47.796,48.397,57.77,57.785,46.062,46.214,1)
tray('Left tray low green front',47.788,48.405,57.378,57.395,46.062,46.174,2)
tray('Left tray bronze pull',48.00,48.17,57.353,57.379,46.11,46.138,4)
for x,y in ((47.87,57.49),(48.12,57.49)):
 for dz in (0,.038,.076):
  tray('Folded drawer linen %.3f %.3f'%(x,dz),x,x+.173,y,y+.184,46.063+dz,46.101+dz,5 if dz!=.038 else 6)
# Fitted shelves remain accessible; leave the right bay floor open for hampers.
for i,(x,y,z) in enumerate([(47.84,57.53,46.410),(48.62,57.56,46.787),(48.85,57.57,47.173)]):
 for j in range(3-i%2):
  box(f'Shelf linen stack {i+1}/{j+1}',x,x+.225,y,y+.208,z+j*.036,z+j*.036+.036,5 if j!=1 else 6)
bpy.context.view_layer.update()
assert all(sig(s.objects[n])==v for n,v in old.items())
assert scene(route)==prior
def tr(obs):
 v=[];f=[]
 for o in obs:
  pos=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices);f.extend(tuple(pos+i for i in p.vertices) for p in o.data.polygons)
 return BVHTree.FromPolygons(v,f)
added=[o for o in c.objects if o.type=='MESH']
native=tr(added);storage=[]
for x in (47.8,47.97,48.2,48.33,48.56,48.8,49.04,49.18):
 for z in (46.55,46.64,46.935,47.31,47.44):
  for y in (57.35,57.405):
   p,*_=native.ray_cast(Vector((x,y,z)),Vector(Y),.47)
   assert p and abs(p.y-57.813)<.00015,(x,z,p)
   storage.append((x,z,round(p.y,5)))
assert len(storage)==80
for pose in (0.,-.125,-.250):
 slide.location.y=pose;bpy.context.view_layer.update()
 for o in slide.children:
  xyz=[o.matrix_world@Vector(v) for v in o.bound_box]
  assert min(p.x for p in xyz)>47.754 and max(p.x for p in xyz)<48.451
  assert min(p.y for p in xyz)>57.1 and max(p.y for p in xyz)<57.813
 assert scene(route)==prior
slide.location.y=0.;bpy.context.view_layer.update()
qa=dict(stage='S287',unchanged_objects=len(old),legacy_objects_hidden_not_deleted=names,closed_new_meshes=len(added),tray_pivots=1,usable_cavity_depth_m=.43,cavity_back_hits=len(storage),unchanged_routes=len(route),tray_positions_checked=3,tray_max_travel_m=.25)
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False)
print(qa)
