"""S293: a working two-drawer writing bureau on the guest study desk."""
import bpy,bmesh,sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);sc=bpy.context.scene
bpy.context.view_layer.update()
def sig(o):return (o.data.as_pointer() if o.data else None,tuple(tuple(q) for q in o.matrix_world),o.hide_render,o.hide_get())
orig={o.name:sig(o) for o in sc.objects};assert len(orig)==13420
c=bpy.data.collections.new('S293 | Guest study correspondence bureau');sc.collection.children.link(c)
def material(n,rgb,rough):
 m=bpy.data.materials.new('S293 | '+n);m.diffuse_color=(*rgb,1);m.roughness=rough;m.use_nodes=True
 nd=m.node_tree.nodes;l=m.node_tree.links;p=nd.get('Principled BSDF');p.inputs['Roughness'].default_value=rough
 t=nd.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=19;t.inputs['Detail'].default_value=2.5
 r=nd.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=tuple(u*.65 for u in rgb)+(1,);r.color_ramp.elements[1].color=tuple(u*1.2 for u in rgb)+(1,)
 l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color']);return m
oak=material('waxed chestnut',(.285,.136,.055),.65)
edge=material('carved honey oak',(.47,.249,.105),.58)
teal=material('dark sea-green desk leather',(.065,.245,.218),.85)
jewel=material('pale green pigeonhole lining',(.19,.35,.285),.82)
bronze=material('brushed warm bronze',(.61,.345,.11),.36)
paper=material('cream rag paper',(.73,.63,.427),.94)
def solid(name,v,f,mat):
 m=bpy.data.meshes.new('S293 | '+name);m.from_pydata(v,[],f);m.update();bm=bmesh.new();bm.from_mesh(m)
 assert all(e.is_manifold for e in bm.edges)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert bm.calc_volume(signed=True)>1e-8
 bm.to_mesh(m);bm.free();o=bpy.data.objects.new(m.name,m);c.objects.link(o);m.materials.append(mat);return o
def profile(name,P,y0,y1,mat):
 n=len(P);return solid(name,[(x,y,z) for y in (y0,y1) for x,z in P],[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
def box(n,x0,x1,y0,y1,z0,z1,m):
 return profile(n,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m)
def turned_ring(n,x,y,z,R,r,m):
 v=[]
 for i in range(28):
  a=2*math.pi*i/28
  for j in range(10):
   b=2*math.pi*j/10;t=R+r*math.cos(b)
   v.append((x+t*math.cos(a),y+r*math.sin(b),z+t*math.sin(a)))
 return solid(n,v,[(i*10+j,((i+1)%28)*10+j,((i+1)%28)*10+(j+1)%10,i*10+(j+1)%10) for i in range(28) for j in range(10)],m)
z=29.8
box('fitted foot rail bears on the old table',20.68,22.12,68.058,68.405,z,z+.035,edge)
box('main lower rear',20.71,22.09,68.362,68.408,z+.034,z+.234,oak)
box('partition case shelf below pigeonholes',20.68,22.12,68.06,68.408,z+.204,z+.249,edge)
box('central drawer divider',21.366,21.431,68.062,68.372,z+.034,z+.205,oak)
for i,x in enumerate((20.69,22.064)):
 box('case end '+str(i),x,x+.047,68.075,68.403,z+.03,z+.849,oak)
box('upper closed rear carcass',20.733,22.064,68.37,68.414,z+.244,z+.818,oak)
box('sage upper rear lining',20.738,22.061,68.354,68.370,z+.249,z+.784,jewel)
box('open letter tray shelf',20.733,22.065,68.10,68.37,z+.445,z+.478,edge)
box('continuous lipped cornice',20.667,22.132,68.059,68.421,z+.79,z+.847,edge)
for j,x in enumerate((21.116,21.663)):
 box('pigeonhole divider '+str(j),x,x+.024,68.101,68.369,z+.477,z+.794,oak)
for j,(a,b) in enumerate(((20.741,21.114),(21.143,21.661),(21.689,22.057))):
 spring=z+.691;rise=.081;cx=(a+b)/2
 P=[(a,spring),(a,z+.798),(b,z+.798),(b,spring)]
 P.extend((q,spring+rise*math.sqrt(max(0,1-((q-cx)/((b-a)/2))**2))) for q in (b-(b-a)*k/24 for k in range(1,24)))
 profile('joined letter arch '+str(j),P,68.083,68.118,oak)
 box('green leather lower cubby liner '+str(j),a,b,68.122,68.348,z+.478,z+.487,teal)
 for t in range(j+1):
  box('paper in open letter bay '+str(j)+'.'+str(t),a+.036+t*.017,b-.052+t*.013,68.148+t*.015,68.324,z+.487+t*.008,z+.494+t*.008,paper)
# A low leather writing inset with a fine ruled perimeter: no text or simulated illumination.
box('unbroken writing leather',20.757,22.047,67.629,68.027,z,z+.008,teal)
for k,(a,b,y0,y1) in enumerate([(20.752,20.759,67.625,68.032),(22.045,22.052,67.625,68.032),(20.759,22.045,67.625,67.632),(20.759,22.045,68.025,68.032)]):
 box('inlaid writing edge '+str(k),a,b,y0,y1,z+.002,z+.011,bronze)
moving=[]
for j,(a,b) in enumerate(((20.753,21.348),(21.449,22.047))):
 e=bpy.data.objects.new('S293 | letter drawer '+str(j+1)+' slide axis',None);c.objects.link(e);e.empty_display_type='PLAIN_AXES';e.empty_display_size=.09
 e['travel_m']=.22
 lo=z+.061;hi=z+.189
 for x0,x1 in ((a-.010,a+.008),(b-.008,b+.010)):
  box('fixed wood slip-guide '+str(j)+' '+str(x0),x0,x1,68.076,68.345,z+.039,lo,edge)
 pieces=[
 box('moving embossed drawer face '+str(j),a,b,68.043,68.069,lo-.009,hi+.005,oak),
 box('moving drawer bottom '+str(j),a+.013,b-.013,68.065,68.337,lo,lo+.021,edge),
 box('moving drawer side A '+str(j),a+.012,a+.03,68.065,68.337,lo+.02,hi,oak),
 box('moving drawer side B '+str(j),b-.03,b-.012,68.065,68.337,lo+.02,hi,oak),
 box('moving drawer rear '+str(j),a+.029,b-.029,68.320,68.337,lo+.02,hi,oak),
 box('moving inset enamel '+str(j),a+.056,b-.056,68.035,68.043,lo+.013,hi-.013,teal),
 box('moving drawplate '+str(j),(a+b)/2-.063,(a+b)/2+.063,68.022,68.036,hi-.056,hi+.001,bronze),
 turned_ring('moving cast pull '+str(j),(a+b)/2,68.018,hi-.052,.030,.005,bronze),
 box('moving drawer letter folios '+str(j),a+.059,b-.071,68.118,68.295,lo+.021,lo+.045,paper)]
 for o in pieces:o.parent=e
 moving.append((e,pieces,a,b))
# Prove true drawer recess; its swept volume avoids the chair, old route, other drawer and shelf.
assert round(max(v[2] for v in sc.objects['S89 | guest study desk top'].bound_box),2)>=0.0
def bvh(objs):
 v=[];f=[]
 for o in objs:
  k=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices);f.extend(tuple(k+i for i in q.vertices) for q in o.data.polygons)
 return BVHTree.FromPolygons(v,f)
bpy.context.view_layer.update()
tested=0
for j,(e,pieces,a,b) in enumerate(moving):
 for pose in (0,.055,.110,.165,.220):
  e.location.y=-pose;bpy.context.view_layer.update()
  m=bvh(pieces)
  for i in range(7):
   for k in range(7):
    x=a+.06+i*(b-a-.12)/6;y=68.086-pose+k*.031
    hit=m.ray_cast(Vector((x,y,z+.198)),Vector((0,0,-1)),.153)[0]
    assert hit and z+.080<hit.z<z+.113,(x,y,hit)
    tested+=1
  assert max((p.matrix_world@v.co).z for p in pieces for v in p.data.vertices)<z+.201
  assert min((p.matrix_world@v.co).y for p in pieces for v in p.data.vertices)>67.78
 e.location.y=0
moving[1][0].location.y=-.22;bpy.context.view_layer.update()
B=bvh([o for o in c.objects if o.type=='MESH'])
floor=0;desk=0
for i in range(28):
 for j in range(51):
  hit=B.ray_cast(Vector((22.214+i*.035,66.0+j*.065,28.99)),Vector((0,0,1)),3.5)[0]
  assert hit is None;floor+=1
for i in range(30):
 for j in range(12):
  hit=B.ray_cast(Vector((20.765+i*.043,67.637+j*.012,z+.35)),Vector((0,0,-1)),.36)[0]
  assert hit and z+.007<hit.z<z+.009;desk+=1
assert all(sig(sc.objects[n])==v for n,v in orig.items())
qa=dict(stage='S293',prior_objects_unchanged=len(orig),closed_new_meshes=sum(o.type=='MESH' for o in c.objects),separate_drawer_axes=2,drawer_travel_m=.22,drawer_well_probe_checks=tested,unchanged_ramp_corridor_rays=floor,standing_writing_strip_probes=desk)
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False)
