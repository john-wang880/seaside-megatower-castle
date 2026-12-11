import bpy,bmesh,json,math,sys
from mathutils import Vector,Matrix
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(sys.argv[-1])
old={o.name:o.matrix_world.copy() for o in bpy.data.objects}
c=bpy.data.collections.new("S297 | Household dry pantry equal-arm balance")
bpy.context.scene.collection.children.link(c)
prefix="S297 | "
X,Y,Z=31.010,45.920,29.828
def material(n,rgb,m=0):
 a=bpy.data.materials.new(prefix+n);a.diffuse_color=(*rgb,1);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=.38
 return a
wood=material("sealed dark walnut",(.25,.102,.040));brass=material("warm burnished brass",(.73,.41,.115),.78)
dark=material("aged edges",(.33,.177,.054),.64);pale=material("bone numerals",(.83,.77,.55));teal=material("lagoon enamel",(.065,.26,.24));felt=material("wool pads",(.095,.084,.058))
def mesh(n,bm,mat):
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 assert all(e.is_manifold for e in bm.edges),n
 m=bpy.data.meshes.new(prefix+n);bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(prefix+n,m);c.objects.link(o);m.materials.append(mat)
 return o
def box(n,co,di,mat,angle=0):
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 M=Matrix.Translation(Vector(co))@Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal((*di,1))
 bm.transform(M);return mesh(n,bm,mat)
def lathe(n,co,prof,mat,axis=(0,0,1)):
 bm=bmesh.new();N=32
 rings=[[bm.verts.new((r*math.cos(j*math.tau/N),r*math.sin(j*math.tau/N),z)) for j in range(N)]for r,z in prof]
 for a,b in zip(rings,rings[1:]):
  for i in range(N):bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i]))
 bm.faces.new(rings[0][::-1]);bm.faces.new(rings[-1])
 bm.transform(Matrix.Translation(Vector(co))@Vector(axis).to_track_quat('Z','Y').to_matrix().to_4x4())
 return mesh(n,bm,mat)
def link(n,a,b,r,mat):
 d=Vector(b)-Vector(a);return lathe(n,a,[(r,0),(r,d.length)],mat,d)
def empty(n):
 o=bpy.data.objects.new(prefix+n,None);c.objects.link(o);return o
def under(o,parent,origin):
 o.parent=parent
 o.data.transform(Matrix.Translation(-Vector(origin)))
 return o
# Exact shelf elevation and independent support samples on existing slab.
s=bpy.data.objects["S194 | Continuous working shelf 1"];dg=bpy.context.evaluated_depsgraph_get()
bv=BVHTree.FromObject(s,dg);inv=s.matrix_world.inverted()
def shelf(x,y):
 p,*_=bv.ray_cast(inv@Vector((x,y,Z+.1)),inv.to_3x3()@Vector((0,0,-1)),.23)
 return (s.matrix_world@p).z if p is not None else None
Z=shelf(X,Y);assert abs(Z-29.83)<.012
for i,dx in enumerate((-.089,.089)):
 for j,dy in enumerate((-.153,.153)):
  for u in (-.011,0,.011):
   for v in (-.011,0,.011):assert abs(shelf(X+dx+u,Y+dy+v)-Z)<.00001
  lathe(f"wool foot {i}{j}",(X+dx,Y+dy,Z),[(.015,0),(.015,.007)],felt)
box("walnut plinth",(X,Y,Z+.021),(.225,.403,.029),wood)
box("enamel inset front",(X-.114,Y,Z+.023),(.005,.166,.015),teal)
for sign in [-1,1]:
 box("brass plinth edge "+str(sign),(X+sign*.102,Y,Z+.037),(.003,.389,.003),brass)
lathe("turned central standard",(X,Y,Z+.035),[(.036,0),(.036,.013),(.022,.021),(.016,.042),(.012,.123),(.02,.141),(.021,.217)],dark)
PIV=(X,Y,Z+.228);axis=empty("knife-edge beam pivot")
axis.location=PIV;axis.rotation_mode='XYZ'
co=axis.constraints.new('LIMIT_ROTATION');co.use_limit_x=co.use_limit_y=co.use_limit_z=True;co.min_x=math.radians(-6);co.max_x=math.radians(6);co.owner_space='LOCAL';co.use_transform_limit=True
lathe("fixed horizontal knife-edge pin",(X-.032,Y,PIV[2]),[(.012,0),(.012,.066)],brass,(1,0,0))
under(box("solid equal-arm beam",PIV,(.018,.422,.018),brass),axis,PIV)
under(lathe("beam boss",PIV,[(.019,-.014),(.019,.014)],dark,(1,0,0)),axis,PIV)
under(link("indicator pointer",(X-.021,Y,PIV[2]),(X-.021,Y,Z+.330),.0027,brass),axis,PIV)
# Turned pan assemblies follow the beam attachment point, not its angle.
for sign in [-1,1]:
 dy=sign*.200; loc=(X,Y+dy,PIV[2]); tick=empty("pan suspension point "+str(sign));tick.parent=axis;tick.location=(0,dy,0)
 h=empty("level hanging pan "+str(sign)); h.location=loc
 q=h.constraints.new('COPY_LOCATION');q.target=tick
 lathe_obj=lathe("spun concave pan "+str(sign),(X,Y+dy,PIV[2]-.134),[(.027,0),(.048,.004),(.067,.016),(.073,.027),(.073,.030),(.069,.030),(.060,.018),(.044,.009),(.025,.005)],brass)
 under(lathe_obj,h,loc)
 for j in range(3):
  a=j*math.tau/3
  under(link("suspension cord "+str(sign)+str(j),(X,Y+dy,PIV[2]-.008),(X+.065*math.cos(a),Y+dy+.065*math.sin(a),PIV[2]-.108),.0019,dark),h,loc)
lathe("large marked counterweight",(X-.063,Y+.136,Z+.036),[(.022,0),(.022,.027),(.011,.032),(.011,.041),(.015,.043),(.015,.049)],dark)
lathe("small marked counterweight",(X-.072,Y+.075,Z+.036),[(.015,0),(.015,.022),(.008,.025),(.008,.031),(.010,.032),(.010,.036)],brass)
for j in range(7):
 box("fixed zero-scale graduation "+str(j),(X-.028,Y+(j-3)*.012,Z+.318),(.004,.002,.009 if j==3 else .005),pale)
box("enamel scale backing",(X-.025,Y,Z+.318),(.004,.091,.018),teal)
link("fixed scale support",(X+.015,Y,Z+.244),(X-.023,Y,Z+.315),.0032,dark)
new=[o for o in c.objects if o.type=='MESH']
bpy.context.view_layer.update()
def bounds(o):return [o.matrix_world@Vector(v) for v in o.bound_box]
n=0
for ang in [-6,0,6]:
 axis.rotation_euler.x=math.radians(ang);bpy.context.view_layer.update()
 for o in new:
  vv=bounds(o); assert all(30.89<v.x<31.14 and 45.64<v.y<46.20 and Z-.0001<=v.z<30.26 for v in vv), (o.name,ang,vv)
  n+=len(vv)
 for o in c.objects:
  if 'level hanging pan' in o.name:assert abs(o.matrix_world.to_quaternion().angle)<.0001
axis.rotation_euler.x=0;bpy.context.view_layer.update()
assert all(bpy.data.objects[k].matrix_world==v for k,v in old.items())
assert len(old)==13551+91
(P/'qa.json').write_text(json.dumps(dict(stage="S297",prior_objects=len(old),added_meshes=len(new),shelf_support_samples=36,limit_pose_bounding_points=n,beam_travel_degrees=[-6,6],pan_assemblies_keep_level=True,shelf_surface_z=Z,route_min_new_x=30.89,screen_max_x=30.57,previous_geometry_changed=False),indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(P/'candidate.blend'),compress=True)
