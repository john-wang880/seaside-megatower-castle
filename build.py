import bpy,bmesh,sys,math,json
from mathutils import Vector,Matrix
from pathlib import Path
P=Path(sys.argv[-1]);s=bpy.context.scene
old={o.name:o.matrix_world.copy() for o in bpy.data.objects}
d=bpy.context.evaluated_depsgraph_get()
def ray(p,v,l):return s.ray_cast(d,Vector(p),Vector(v),distance=l)
Y=60.70; Z0=46.865; Z1=48.905; HALF=.735
X=[35.155,36.645]; g=[1,-1]
# Original glazing and jambs must be exactly where the design expects them.
lanes=[(35.35+j*.10,46.98+k*.15) for j in range(12) for k in range(13)
       if abs(35.35+j*.10-35.90)>.025]
def sight():
 return [(r[4].name,round(r[1].y,5)) if r[0] else None for x,z in lanes
         for r in [ray((x,59.48,z),(0,1,0),4)]]
base=sight()
assert all(r is not None and 'window 1' in r[0] and r[1]>62.9 for r in base)
for i,x in enumerate(X):
 for z in (47.06,48.70):
  r=ray((x+g[i]*.09,Y,z),(-g[i],0,0),.24)
  assert r[0] and 'window 1 jamb' in r[4].name
c=bpy.data.collections.new("S299 | North watch window storm shutters");s.collection.children.link(c)
def mat(n,v,metal=0):
 a=bpy.data.materials.new("S299 | "+n);a.diffuse_color=(*v,1);a.use_nodes=True
 p=a.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*v,1);p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=.48
 return a
blue=[mat("oiled indigo board "+str(i),(.061+.019*i,.146+.012*i,.193+.017*i)) for i in range(4)]
ash=mat("silver ash rebates",(.45,.263,.114));shadow=mat("deep painted frame",(.038,.077,.10))
copper=mat("bronze straps",(.50,.272,.093),.76);obs=mat("blackened bronze",(.16,.096,.051),.7)
line=mat("chalk pale inlay",(.66,.56,.33))
def made(n,b,m,parent=None):
 bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);assert all(e.is_manifold for e in b.edges)
 mesh=bpy.data.meshes.new("S299 | "+n);b.to_mesh(mesh);b.free();o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o);mesh.materials.append(m)
 if parent:o.parent=parent
 return o
def box(n,p,diam,m,parent=None,angle=0):
 b=bmesh.new();bmesh.ops.create_cube(b,size=1)
 b.transform(Matrix.Translation(Vector(p))@Matrix.Rotation(angle,4,'Y')@Matrix.Diagonal((*diam,1)))
 return made(n,b,m,parent)
def cyl(n,pt,dr,r,length,m,parent=None):
 b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=16,radius1=r,radius2=r,depth=length)
 b.transform(Matrix.Translation(Vector(pt))@Vector(dr).to_track_quat('Z','Y').to_matrix().to_4x4())
 return made(n,b,m,parent)
axes=[]; moving=[]
for i,x in enumerate(X):
 sign=g[i];tag=('West' if i==0 else 'East')
 a=bpy.data.objects.new("S299 | "+tag+" shutter control",None);c.objects.link(a);a.location=(x,Y,0);a.rotation_mode="XYZ"
 a.empty_display_size=.12;co=a.constraints.new('LIMIT_ROTATION');co.owner_space='LOCAL';co.use_limit_x=co.use_limit_y=co.use_limit_z=True;co.min_z=math.radians(0 if sign==1 else -84);co.max_z=math.radians(84 if sign==1 else 0);co.use_transform_limit=True
 a["Use"]="Rotate local Z from closed to its bounded parked pose inside the window reveal"
 axes.append(a)
 def B(n,u,v,z,w,dep,h,m,angle=0):return box(tag+' '+n,(sign*u,v,z),(w,dep,h),m,a,angle)
 h=Z1-Z0;zc=(Z1+Z0)/2
 # One solid shutter with applied surface boards and frame; no paper-thin leaves.
 B("continuous timber core",.369,0,zc,.725,.031,h-.012,shadow)
 for k in range(8):
  B("painted tongued board "+str(k),.064+k*.088,-.020,zc,.085,.019,h-.058,blue[(k+i)%4])
 for u in (.033,.713):
  B("vertical raised stile",u,-.038,zc,.039,.023,h,ash)
  B("recess edge bead",u,-.051,zc,.007,.006,h-.04,line)
 for z in (Z0+.033,Z1-.033):
  B("jointed head or sill rail",.37,-.038,z,.713,.023,.055,ash)
 for z in (47.14,48.65):
  B("riveted hinge strap",.187,-.058,z,.337,.020,.056,copper)
  for u in (.055,.15,.23,.32):
   cyl(tag+" rolled strap stud",(sign*u,-.071,z),(0,1,0),.009,.008,obs,a)
  # Fixed socket overlaps the masonry on its outside half.
  box(tag+" bearing seat",(x-sign*.060,Y,z),(.055,.089,.105),obs)
  box(tag+" bearing collar",(x-sign*.028,Y,z),(.041,.033,.044),copper)
  cyl(tag+" fixed spindle",(x,Y,z),(0,0,1),.017,.091,copper)
  cyl(tag+" rotating knuckle",(sign*.004,0,z),(0,0,1),.021,.051,obs,a)
 for u in (.63,.68):
  cyl(tag+" ring pull stud",(sign*u,-.057,47.87),(0,1,0),.019,.039,obs,a)
 B("bronze handle bridge",.657,-.099,47.87,.080,.029,.021,copper)
 B("upper diagonal brace",.362,.025,47.92,.734,.020,.052,ash,sign*.0)
 moving.extend(a.children)
d=bpy.context.evaluated_depsgraph_get();prev=sight()
closed_hits=sum(1 for r in prev if r and r[0].startswith('S299 |'))
assert closed_hits>=len(lanes)-3,(closed_hits,len(lanes))
n=0
for angle in (0,18,38,58,75,84):
 for i,a in enumerate(axes):a.rotation_euler.z=math.radians(angle*g[i])
 bpy.context.view_layer.update()
 for o in moving:
  vv=[o.matrix_world@Vector(q) for q in o.bound_box]
  assert all(35.098<v.x<36.702 and 60.565<v.y<61.46 and 46.84<v.z<48.921 for v in vv),(angle,o.name,vv)
  n+=len(vv)
park=sight();assert park==base,[(x,p,b) for x,p,b in zip(lanes,park,base) if p!=b][:5]
assert len(old)==13736 and all(bpy.data.objects[k].matrix_world==v for k,v in old.items())
stats=dict(stage='S299',previous_objects=len(old),new_closed_meshes=sum(o.type=='MESH' for o in c.objects),hinge_controls=len(axes),original_glass_sightlines=len(lanes),closed_intercepted=closed_hits,open_baseline_exact=park==base,pose_bounding_points=n,verified_existing_jamb_mounts=4)
(P/'qa.json').write_text(json.dumps(stats,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(P/'candidate.blend'),compress=True)
