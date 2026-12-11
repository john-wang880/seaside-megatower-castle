"""Build S300: paired southeast slate promontories cut apart by an open tidal cleft."""
import bpy,bmesh,math,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(sys.argv[-1])
S=bpy.context.scene
ORIGINAL=('V010 | headland with local stair-edge clearance','V008 | coastal rock blades locally excavated for approach')
LAND=[bpy.data.objects[k] for k in ORIGINAL]
before={o.name:(o.data.name if o.data else None,tuple(tuple(row) for row in o.matrix_world),o.hide_render,tuple(c.name for c in o.users_collection)) for o in bpy.data.objects}
assert len(before)==13812 and not any(k.startswith('S300 |') for k in before)
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
roots=list(map(tree,LAND))
def ground(x,y):
 return max((p.z for t in roots if (p:=t.ray_cast(Vector((x,y,40)),Vector((0,0,-1)),90)[0]) is not None),default=-100.)
def rgb(name,c):
 m=bpy.data.materials.new('S300 | '+name)
 m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.86
 return m
mats=[rgb(n,c) for n,c in [('blue grey exposed slate',(.256,.298,.319)),('cool fracture plane',(.19,.231,.254)),('oxidised bedding',(.352,.283,.204)),('tidal wet slate',(.113,.174,.186)),('grey weathered cap',(.308,.331,.33))]]
col=bpy.data.collections.new('S300 | Southeast split cape and tidal cleft');S.collection.children.link(col)
def block(label,y0,L,xroot,extend,height,phase):
 # XS in each row creates a crest, broad bench, eroded break, and submerged apron.
 knots=[(0,0),(.17,.99),(.30,.91),(.42,.57),(.49,.51),(.64,.45),(.71,.09),(.86,-.24),(1,-.69)]
 nr=43;nk=len(knots);pts=[]; samples=[]
 for j in range(nr):
  s=j/(nr-1);y=y0+L*s
  shape=math.sin(math.pi*s)**.70
  root=xroot+.42*math.sin(3.7*s+phase)-.65*(1-shape)
  gr=ground(root,y);assert gr>1.7,(root,y,gr)
  width=2.6+extend*shape+.45*math.sin(21*s+phase)*shape
  crown=.48+height*shape+.38*math.sin(18*s+phase)*shape
  for k,(u,h) in enumerate(knots):
   x=root+width*u+.40*shape*math.sin(15*s+k*.82+phase)*math.sin(math.pi*u)
   yy=y+.36*math.sin(math.pi*s)*u+.15*shape*u*math.sin(14*s+u*5)
   jitter=shape*math.sin(35*s+k*.47+phase)*.12
   z=min(gr-.60,crown+.12) if k==0 else crown*h+jitter+.14*math.sin(8*s+k)*shape
   if k==0: samples.append((x,yy,ground(x,yy)-z))
   pts.append((x,yy,z))
  x,yy,z=pts[-1]
  pts.extend([(x-.10,yy,-2.15-.25*shape),(root-.23,y,-2.26)])
 row=nk+2;faces=[];mi=[]
 for j in range(nr-1):
  for k in range(row):
   a=j*row+k;b=j*row+(k+1)%row;c=b+row;d=a+row
   if k<nk-1 and (j+k)%4==0:
    fs=[(a,b,d),(b,c,d)]
   else: fs=[(a,b,c,d)]
   idx=(4 if k in (0,1) else 1 if k in (2,5) else 2 if k==3 and 5<j<35 else 0 if k in (3,4) else 3)
   if idx in (0,4) and (3*j+k*11)%19 in (1,3):idx=1
   faces.extend(fs);mi.extend([idx]*len(fs))
 faces.extend([tuple(reversed(range(row))),tuple(range((nr-1)*row,nr*row))]);mi.extend([1,1])
 mesh=bpy.data.meshes.new('S300 | '+label);mesh.from_pydata(pts,[],faces)
 for m in mats:mesh.materials.append(m)
 for p,idx in zip(mesh.polygons,mi):p.material_index=idx
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert not [e for e in bm.edges if not e.is_manifold]
 assert all(f.calc_area()>0.0001 for f in bm.faces)
 assert abs(bm.calc_volume())>12
 bm.to_mesh(mesh);bm.free();mesh.update()
 ob=bpy.data.objects.new(mesh.name,mesh);col.objects.link(ob)
 assert min(g for _,_,g in samples)>.25
 return ob,min(g for _,_,g in samples)
A,a=block('south slate tongue',-32.8,8.3,86.0,12.4,4.7,.5)
B,b=block('north slate buttress',-22.4,10.1,89.0,14.8,6.5,1.6)
new=list(map(tree,(A,B)))
basewater=tree(bpy.data.objects['Open sea | rippled three-dimensional water surface'])
def top(t,x,y):
 p=t.ray_cast(Vector((x,y,45)),Vector((0,0,-1)),100)[0]
 return p.z if p is not None else -100
nraised=0;above=[0,0]
for i in range(112):
 x=87.0+.15*i
 for j in range(140):
  y=-33+.15*j; old=max(ground(x,y),top(basewater,x,y))
  for k,t in enumerate(new):
   if top(t,x,y)>old+.45: above[k]+=1
assert min(above)>300,above
mouth=[(x,-23.1) for x in (96.8,97.9,99.,101.,103.,105.)]
assert all(max(top(t,x,y) for t in new)<-.5 and ground(x,y)<.2 for x,y in mouth)
for k,v in before.items():
 o=bpy.data.objects[k];assert v==(o.data.name if o.data else None,tuple(tuple(row) for row in o.matrix_world),o.hide_render,tuple(q.name for q in o.users_collection)),k
proof=dict(previous_objects_retained=len(before),new_closed_geology_meshes=len(new),above_prior_surface_grid_points=above,landward_root_depth_min_m=[round(a,5),round(b,5)],mouth_samples=mouth,submerged_apron=True,water_surface_changed=False,static_landform=True)
(P/'qa.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'candidate.blend'),compress=True)
