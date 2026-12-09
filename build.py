"""S261: built-in work bay between dry-goods and dish storage."""
import bpy,bmesh,sys,hashlib,json,math
from mathutils import Vector
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]);p.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene; pre='S261 | '
def fingerprint():
 return hashlib.sha256(repr([(o.name,o.data.name if o.data else None,tuple(tuple(r) for r in o.matrix_world)) for o in s.objects if not o.name.startswith(pre)]).encode()).hexdigest()
fp=fingerprint()
def ray(a,d,l):
 h,q,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(a),Vector(d),distance=l)
 return (o.name,tuple(round(x,5) for x in q)) if h else None
aisle=[((x,46.97,z),(0,1,0),2.17) for x in (28.4,28.7,29,29.3,29.6,29.9,30.15) for z in (29.12,29.45,29.78,30.25,30.85,31.08)]
aisle += [((x,y,29.23),(0,0,-1),.5) for x in (29.2,29.6,30,30.25) for y in (47.2,47.45,47.7,47.95,48.2,48.45,48.7)]
work=[(x,y) for x in (30.57,30.74,30.9,31.08,31.25,31.4,31.57) for y in (47.27,47.45,47.63,47.81,47.99,48.17,48.35,48.53,48.69)]
prior=[ray(a,d,l) for a,d,l in aisle]
beforetops=[ray((x,y,30.1),(0,0,-1),1.3) for x,y in work]
assert all(q and abs(q[1][2]-29)<.035 for q in beforetops),beforetops
for x in (30.5,30.8,31.15,31.5):
 for y in (47.24,47.47,47.7,47.93,48.16,48.39,48.68):
  for z in (29.237,29.53,29.78,30.15,30.62):
   assert not ray((x-.035,y,z),(1,0,0),.07), (x,y,z)
c=bpy.data.collections.new(pre+'Kitchen stone transfer work bay');s.collection.children.link(c)
def mat(n,k,r):
 m=bpy.data.materials.new(pre+n);m.diffuse_color=(*k,1);m.use_nodes=True
 q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*[(j/1.25)**1.7 for j in k],1);q.inputs['Roughness'].default_value=r
 return m
stone=mat('shell limestone',(.67,.55,.39),.75);base=mat('ashlar footing',(.49,.43,.32),.84)
slate=mat('soapstone working surface',(.26,.39,.36),.45);oak=mat('warm oak lower staging rack',(.42,.26,.12),.59)
blue=[mat('glazed tile '+str(i),k,.30) for i,k in enumerate([(.22,.45,.50),(.25,.51,.54),(.30,.52,.53),(.20,.42,.47),(.28,.48,.51)])]
cream=mat('bone white glaze border',(.75,.67,.46),.37)
def prism(n,pts,z0,z1,m):
 ns=len(pts);v=[(a,b,z) for z in (z0,z1) for a,b in pts];f=[tuple(reversed(range(ns))),tuple(range(ns,ns*2))]+[(i,(i+1)%ns,(i+1)%ns+ns,i+ns) for i in range(ns)]
 mesh=bpy.data.meshes.new(pre+n);mesh.from_pydata(v,[],f);mesh.update()
 b=bmesh.new();b.from_mesh(mesh);bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);assert all(e.is_manifold for e in b.edges);b.to_mesh(mesh);b.free()
 o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o);mesh.materials.append(m)
def box(n,x0,x1,y0,y1,z0,z1,m,b=.012):
 t=min(b,(x1-x0)/4,(y1-y0)/4)
 prism(n,[(x0+t,y0),(x1-t,y0),(x1,y0+t),(x1,y1-t),(x1-t,y1),(x0+t,y1),(x0,y1-t),(x0,y0+t)],z0,z1,m)
def leg(y):
 box('wide mortared footing '+str(y),30.58,31.64,y-.026,y+.189,28.992,29.12,base)
 for i in range(3):
  box('bonded pier ashlar '+str(y)+' '+str(i),30.62,31.61,y,y+.165,29.12+.244*i,29.359+.244*i,stone)
 box('pillow cap '+str(y),30.57,31.64,y-.025,y+.19,29.847,29.945,stone)
leg(47.24);leg(48.54)
box('single honed stone counter',30.49,31.69,47.19,48.77,29.945,30.03,slate,.028)
box('continuous wallguard base',31.64,31.77,47.21,48.75,29.994,30.083,stone)
box('backsplash bed',31.696,31.770,47.24,48.72,30.078,30.7,base)
for i in range(3):
 for j in range(9):
  y=47.245+j*.163;z=30.09+i*.193
  box('hand glazed back tile '+str(i)+'-'+str(j),31.666,31.720,y,y+.157,z,z+.187,blue[(i*13+j*17+i*j)%len(blue)],.006)
box('glazed capping rail',31.642,31.767,47.224,48.747,30.668,30.72,cream)
for i in range(8):
 x=30.68+i*.114
 box('open crock staging cradle stave '+str(i),x,x+.092,47.378,48.584,29.425,29.48,oak)
for j in (47.37,48.533):
 box('oak rack side bearer '+str(j),30.63,31.61,j,j+.073,29.36,29.437,oak)
bpy.context.view_layer.update()
assert fp==fingerprint() and prior==[ray(a,d,l) for a,d,l in aisle]
hits=[ray((x,y,30.1),(0,0,-1),.3) for x,y in work]
assert all(h and h[0].startswith(pre+'single honed') and abs(h[1][2]-30.03)<.001 for h in hits),hits
under=[ray((30.43,y,z),(1,0,0),1.15) for y in (47.45,47.68,47.91,48.13,48.36,48.49) for z in (29.55,29.64,29.74,29.83)]
assert not any(x and x[0].startswith(pre) for x in under),under
c['S261_route_clearance_checks']=len(aisle)
q=dict(stage='S261',work_bay_xyz_m=[1.20,1.58,1.03],unchanged_aisle_probes=len(aisle),support_void_probes=len(under),continuous_top_hits=len(hits),closed_meshes=len(c.objects),untouched_original_objects=len(s.objects)-len(c.objects))
(p/'qa.json').write_text(json.dumps(q,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'candidate.blend'),compress=True)
print('S261_QA',q)
