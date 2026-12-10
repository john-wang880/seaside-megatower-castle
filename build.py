"""S289: an independent fold-down kitchen landing board beside the grain console."""
import bpy,sys,json,math,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene
def sig(o):return(o.data.as_pointer() if o.data else None,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_get())
old={o.name:sig(o) for o in s.objects};assert len(old)==13282
wall='S89 | living kitchen divider pier'
def ray(p,d,depth):
 h,v,n,i,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(p),Vector(d),distance=depth)
 return (o.name,tuple(round(a,5) for a in v)) if h else None
def rayd(p,d,depth,dg):
 h,v,n,i,o,m=s.ray_cast(dg,Vector(p),Vector(d),distance=depth)
 return (o.name,tuple(round(a,5) for a in v)) if h else None
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
ys=44.02;xc=20.100;zc=29.905
# The worktop stows vertically and never enters the centerline strips or either doorway.
route=[((x,y,29.28+j*.248),(0,0,1),.095) for j in range(9) for x in [20.90+i*.14 for i in range(11)] for y in [42.40+i*.22 for i in range(32)]]
passage=[((21.13+i*.105,41.93,29.11+j*.18),(0,1,0),.34) for i in range(13) for j in range(13)]
floor=[((20.88+i*.13,42.49+j*.33,29.21),(0,0,-1),.36) for i in range(12) for j in range(22)]
rays=route+passage+floor
def vacant(p,d,z):return rayd(p,d,z,dg) is None
for i in range(13):
 for j in range(16):
  y=ys-.72+i*.12;z=29.32+j*.079
  assert vacant((20.024,y,z),(1,0,0),.77),(y,z,rayd((20.024,y,z),(1,0,0),.77,dg))
for y in (ys-.72,ys+.72):
 for z in (29.66,30.4):
  h=rayd((20.045,y,z),(-1,0,0),.09,dg);assert h and h[0]==wall and abs(h[1][0]-20)<.008,h
co=bpy.data.collections.new('S289 | Fold-down grain landing board');s.collection.children.link(co)
M={}
for key,c,r,m in [('ironwood',(.25,.115,.044),.72,0),('ash',(.55,.33,.141),.64,0),('edge ash',(.66,.417,.193),.58,0),('limestone',(.62,.52,.368),.85,0),('bronze',(.446,.238,.078),.38,.68),('sea enamel',(.048,.29,.241),.46,.08),('slate',(.19,.227,.211),.71,0)]:
 a=bpy.data.materials.new('S289 | '+key);a.use_nodes=True;a.roughness=r;a.diffuse_color=(*c,1)
 n=a.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m
 if key in ('ash','edge ash','ironwood'):
  t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=8;tx=n.new('ShaderNodeTexCoord');mult=n.new('ShaderNodeVectorMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=(1.4,10,29)
  l=a.node_tree.links;l.new(tx.outputs['Generated'],mult.inputs[0]);l.new(mult.outputs['Vector'],t.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=tuple(v*.51 for v in c)+(1,);ramp.color_ramp.elements[1].color=tuple(v*1.40 for v in c)+(1,)
  l.new(t.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 M[key]=a
axis=bpy.data.objects.new('S289 | Hinge axis: Y 0° working, −90° stowed',None);co.objects.link(axis);axis.location=(xc,ys,zc)
axis['working_angle_deg']=0.;axis['stowed_angle_deg']=-90.;axis['usage']='With board unloaded, rotate its Y axis. Fixed brackets support the open board.'
def mesh(n,v,f,mat,mov=False):
 name='S289 | '+n
 if mov:v=[(x-xc,y-ys,z-zc) for x,y,z in v]
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.materials.append(M[mat]);d.update()
 b=bmesh.new();b.from_mesh(d);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));assert all(e.is_manifold for e in b.edges) and abs(b.calc_volume())>1e-9;b.to_mesh(d);b.free()
 o=bpy.data.objects.new(name,d);co.objects.link(o)
 if mov:o.parent=axis
 return o
def poly(n,p,lo,hi,mat,mov=False):
 j=len(p);v=[(x,y,z) for y in (lo,hi) for x,z in p]
 f=[tuple(reversed(range(j))),tuple(range(j,j*2))]+[(i,(i+1)%j,(i+1)%j+j,i+j) for i in range(j)]
 return mesh(n,v,f,mat,mov)
def box(n,x0,x1,y0,y1,z0,z1,mat,mov=False):
 return poly(n,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,mat,mov)
def cyl(n,x,z,y0,y1,rad,m,move=False):
 return poly(n,[(x+rad*math.cos(i*math.tau/20),z+rad*math.sin(i*math.tau/20)) for i in range(20)],y0,y1,m,move)
for side in [-1,1]:
 y=ys+.67*side
 box(f'wall mount infill {side}',19.992,20.066,y-.085,y+.085,29.661,30.019,'slate')
 poly(f'carved limestone corbel {side}',[(19.985,29.682),(20.10,29.684),(20.17,29.72),(20.25,29.78),(20.40,29.812),(20.46,29.86),(20.46,29.879),(19.985,29.879)],y-.085,y+.085,'limestone')
 box(f'working support pad {side}',20.33,20.47,y-.082,y+.082,29.875,29.887,'ironwood')
 cyl(f'bronze bearing {side}',xc,zc,y-.082,y+.082,.029,'bronze')
 cyl(f'pin end inside bearing {side}',xc,zc,y-.096,y+.096,.018,'sea enamel')
 box(f'bronze rotating shoulder {side}',20.085,20.273,y-.044,y+.044,29.892,29.920,'bronze',True)
# Closed working surface, three joined planks and a chamfered front lip.
for j in range(3):
 xa=20.124+j*.196; xb=xa+.1956
 box(f'joined ash plank {j+1}',xa,xb,ys-.772,ys+.772,29.885,29.936,'ash' if j!=1 else 'edge ash',True)
poly('rounded front apron',[(20.70,29.887),(20.732,29.871),(20.758,29.888),(20.766,29.919),(20.748,29.936),(20.70,29.936)],ys-.775,ys+.775,'ironwood',True)
for sid in [-1,1]:
 y=ys+sid*.782
 box(f'raised end batten {sid}',20.130,20.734,y-.015,y+.015,29.919,29.956,'edge ash',True)
 box(f'inlaid apron at end {sid}',20.758,20.766,ys+sid*.48-.20,ys+sid*.48+.20,29.892,29.903,'sea enamel',True)
for k in range(4):
 y=ys+(k-1.5)*.23
 box(f'central chevron accent {k+1}',20.757,20.768,y-.064,y+.064,29.909,29.914,'bronze',True)
# Lower wall panel and mid-height hanging rail define a useful sorting zone; not a doorway.
for k in range(5):
 y=ys-.762+k*.309
 box(f'vertical splash-back plank {k+1}',19.995,20.031,y,y+.302,29.322,29.82,'ironwood')
for y in (ys-.77,ys+.70):
 box('stow receiving block',19.992,20.052,y,y+.071,30.472,30.53,'limestone')
 bpy.context.view_layer.update()
new=len(co.objects);ch=list(axis.children)
def inspect_pose(a):
 axis.rotation_euler.y=math.radians(a);bpy.context.view_layer.update()
 vv=[o.matrix_world@v.co for o in ch for v in o.data.vertices]
 assert min(v.x for v in vv)>20.034 and max(v.x for v in vv)<20.78
 assert min(v.z for v in vv)>29.85 and max(v.z for v in vv)<30.59
 V=[];F=[]
 for o in co.objects:
  if o.type!='MESH':continue
  j=len(V);V.extend(o.matrix_world@v.co for v in o.data.vertices)
  F.extend(tuple(j+i for i in f.vertices) for f in o.data.polygons)
 tree=BVHTree.FromPolygons(V,F)
 assert all(tree.ray_cast(Vector(p),Vector(d),z)[0] is None for p,d,z in rays)
 return round(max(v.x for v in vv),5),round(max(v.z for v in vv),5)
poses={str(a):inspect_pose(a) for a in (0,-15,-30,-45,-60,-75,-90)}
assert poses['-90'][0]<20.167
axis.rotation_euler.y=0;bpy.context.view_layer.update()
g=bpy.context.evaluated_depsgraph_get()
for y in (ys-.67,ys+.67):
 a=rayd((20.40,y,30.00),(0,0,-1),.12,g);assert a and 'ash plank' in a[0],a
 b=rayd((20.40,y,29.87),(0,0,1),.025,g);assert b and 'support pad' in b[0],b
assert all(sig(s.objects[k])==v for k,v in old.items())
qa=dict(stage='S289',older_objects_unchanged=len(old),new_objects=new,moving_parts=len(ch),worktop_width_m=1.55,working_depth_m=.641,stowed_wall_projection_m=poses['-90'][0]-20,poses=poses,unchanged_route_probes=len(rays),sampled_clear_mount_probes=13*16,corbels=2)
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False)
print(qa)
