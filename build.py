import bpy,bmesh,math,sys,os,json
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene;old=len(bpy.data.objects)
c=bpy.data.collections.new('S277 | Sliding pantry screens');s.collection.children.link(c)
def mat(n,col,metal=0):
 m=bpy.data.materials.new('S277 | '+n);m.diffuse_color=(*col,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.57;return m
oak=mat('waxed dark elm',(.22,.115,.062));sea=mat('glazed sage louvers',(.118,.286,.26));br=mat('worn brass',(.58,.335,.121),.6)
def boxparts(n,items,materials,parent=None):
 bm=bmesh.new()
 for x0,x1,y0,y1,z0,z1,j,ang in items:
  xc,zc=(x0+x1)/2,(z0+z1)/2
  def pos(x,y,z):
   return (xc+math.cos(ang)*(x-xc)+math.sin(ang)*(z-zc),y,zc-math.sin(ang)*(x-xc)+math.cos(ang)*(z-zc))
  v=[bm.verts.new(pos(x,y,z)) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1)]
  for k in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]:
   bm.faces.new([v[i] for i in k]).material_index=j
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 mesh=bpy.data.meshes.new(n);bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new('S277 | '+n,mesh);c.objects.link(o)
 for m in materials:mesh.materials.append(m)
 if parent:o.parent=parent
 return o
def q(x0,x1,y0,y1,z0,z1,j=0,ang=0):return (x0,x1,y0,y1,z0,z1,j,ang)
# Parent model's pantry is x >= 30.30. The front of both tracks remains behind the native jamb face.
y0=45.106; width=.885; lane=.12; travel=.897; sill=29.132
items=[q(30.34,30.57,45.093,46.908,29.106,29.133,0),q(30.34,30.57,45.093,46.908,30.837,30.89,0)]
for x in (30.397,30.517):
 for dx in (-.039,.039):
  items.extend([q(x+dx-.008,x+dx+.008,45.101,46.9,29.129,29.153,1),q(x+dx-.008,x+dx+.008,45.101,46.9,30.82,30.852,1)])
 for yy in (45.102,46.889):
  items.append(q(x-.033,x+.033,yy,yy+.011,29.129,29.184,1))
boxparts('Jamb seated twin bypass tracks',items,[oak,br])
deps=[]
for i in range(2):
 root=bpy.data.objects.new('S277 | '+('Front wing travel' if i==0 else 'Rear wing travel'),None); c.objects.link(root)
 root.empty_display_size=.11;root.location=(30.397+i*lane,y0+travel,sill);root['closed_y']=y0 if i==0 else y0+travel;root['fully_parked_y']=y0+travel;root['travel_m']=travel if i==0 else 0
 deps.append(root)
 L=width;H=1.704
 items=[q(-.029,.029,0,.065,.016,H-.023,0),q(-.029,.029,L-.065,L,.016,H-.023,0),q(-.03,.029,.064,L-.064,.016,.105,0),q(-.03,.029,.064,L-.064,H-.11,H-.023,0),q(-.031,.029,.065,L-.065,.547,.617,0),q(-.03,.029,.065,L-.065,1.12,1.18,0)]
 for zm,zM in ((.111,.542),(.624,1.115),(1.187,1.59)):
  count=math.floor((zM-zm)/.053)
  for j in range(count): 
   z=zm+.023+j*.053
   items.append(q(-.023,.022,.059,L-.059,z-.014,z+.014,1,-.53))
 # Recessed large bottom handle lip sits very close to the face to avoid both moving planes colliding.
 items.extend([q(-.045,-.027,.093,.186,.696,.728,2),q(-.045,-.027,.093,.186,.875,.907,2),q(-.051,-.039,.105,.173,.722,.881,2)])
 boxparts('Glazed vented screen '+str(i+1),items,[oak,sea,br],root)
def cast(seqs):
 d=bpy.context.evaluated_depsgraph_get()
 hits=[]
 for a,v,L in seqs:
  hp,p,n,j,o,m=s.ray_cast(d,Vector(a),Vector(v),distance=L)
  hits.append((o.name,round(p.x,4),round(p.y,4),round(p.z,4)) if hp else None)
 return hits
bpy.context.view_layer.update()
route=[((x,44.63,z),(0,1,0),2.72) for x in (28.95,29.15,29.35,29.55,29.73,29.92,30.11,30.21) for z in (29.2,29.55,30.15,30.65,30.9)]
floor=[((x,y,29.75),(0,0,-1),1.0) for x in (29.32,29.62,30,30.21) for y in (45.14,45.44,45.74,46.04,46.34,46.64,46.86)]
front=[((30.23,y,z),(1,0,0),.37) for y in (45.21,45.37,45.52,45.69,45.83,45.92) for z in (29.718,30.225,30.656,30.27)]
open0=cast(front);assert all(x is None for x in open0),open0
m0=cast(route+floor)
c.hide_viewport=True;bpy.context.view_layer.update();assert cast(route+floor)==m0
c.hide_viewport=False;bpy.context.view_layer.update()
xs=[[p.x for p in (child.matrix_world@Vector(v) for child in root.children for v in child.bound_box)] for root in deps]
gap=min(xs[1])-max(xs[0]);assert gap>.025 and max(xs[1])<30.65 and min(xs[0])>30.30
deps[0].location.y=y0;bpy.context.view_layer.update()
close=cast(front)
n=sum(bool(x and x[0].startswith('S277')) for x in close)
assert n>=12,(n,close)
assert cast(route+floor)==m0
deps[0].location.y=y0+travel;bpy.context.view_layer.update();assert cast(front)==open0
assert len(bpy.data.objects)==old+5
qa={'parent':'S276','old_objects':old,'native_route_probes_unchanged_between_panel_states':len(m0),'open_access_rays':len(open0),'closed_panel_ray_hits':n,'x_interior_min':round(min(xs[0]),3),'min_lane_gap_m':round(gap,3),'shelf_front_gap_m':round(30.65-max(xs[1]),3),'single_moving_wing_travel_m':travel,'parked_aperture_m':travel,'geometry_notice':'Static default parked. Front wing can translate along world Y in its native track; no runtime animation, sealing or hardware physics.'}
with open(os.path.join(out,'qa.json'),'w') as f: json.dump(qa,f,indent=2)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'candidate.blend'))
