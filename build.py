"""S281: real blind arched folio recess on the owner chamber side of its partition."""
import sys,math,json
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
name='S89 | north rooms crosshall wall pier.001'
wall=s.objects[name]
tag='S281 | Owner chamber folio recess'
def ray(x,y,z,d):
 h,p,n,i,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector(d),distance=5)
 return (o.name,tuple(round(v,5) for v in p)) if h else None
def stamp(o):
 return (o.data.as_pointer() if o.data else 0,tuple(tuple(r) for r in o.matrix_world),o.hide_render)
old={o.name:stamp(o) for o in s.objects}
front=[(15.2+i*.1,57.65,z,(0,-1,0)) for i in range(19) for z in (29.94,30.08,30.29,30.43,30.66,30.79)]
back=[(14.55+i*.115,55.95,29.25+j*.142,(0,1,0)) for i in range(25) for j in range(14)]
flo=[(12.3+i*.17,57.38+j*.135,30.65,(0,0,-1)) for i in range(32) for j in range(9)]
outside=[(x,57.4,z,(0,-1,0)) for x in (14.28,14.48,14.65,17.42,17.68,17.92) for z in (29.52,29.8,30.14,30.49,30.82,31.16,31.49)]
oldfront=[ray(*r) for r in front]
norms=[[ray(*r) for r in qs] for qs in (back,flo,outside)]
assert all(q and q[0]==name and abs(q[1][1]-56.6)<.005 for q in oldfront)
c=bpy.data.collections.new(tag);s.collection.children.link(c)
def mat(n,rgb):
 m=bpy.data.materials.new(tag+' | '+n);m.diffuse_color=(*rgb,1);return m
stone=mat('carved pale limestone',(.62,.52,.37));edge=mat('inner burnished cream stone',(.76,.64,.44));oak=mat('fumed sea oak',(.29,.158,.075));teal=mat('unglazed sea-green back',(.060,.24,.215));brass=mat('warm brass stops',(.51,.32,.115))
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
cx=16.1;r=1.095;spring=30.91;rise=.32;zbase=29.77
def arch(r0,rise0,base,steps=32):
 return [(cx-r0,base),(cx+r0,base)]+[(cx+r0*math.cos(math.pi*i/steps),spring+rise0*math.sin(math.pi*i/steps)) for i in range(steps+1)]
cut=prism('temporary blind arched cutter',arch(r,rise,zbase),56.385,56.780)
pre_faces=len(wall.data.polygons)
mod=wall.modifiers.new('Blind folio arch; corridor face retained','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
bpy.context.view_layer.objects.active=wall
with bpy.context.temp_override(object=wall,active_object=wall):
 bpy.ops.object.modifier_apply(modifier=mod.name)
cutmesh=cut.data;bpy.data.objects.remove(cut,do_unlink=True);bpy.data.meshes.remove(cutmesh)
bm=bmesh.new();bm.from_mesh(wall.data)
assert len(bm.faces)>pre_faces and all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume())>0;bm.free()
prism('sea-green blind back',arch(r-.012,rise-.009,zbase+.01),56.3855,56.401,teal)
# limestone framing, true five-sided reveal and segmental crown
for side in (-1,1):
 x=cx+side*r
 a,b=(x-.12,x+.012) if side<0 else (x-.012,x+.12)
 cube('jamb foot',a-.012,b+.012,56.587,56.70,zbase-.075,zbase+.035,edge)
 cube('tall limestone jamb',a,b,56.589,56.674,zbase+.034,spring+.008,stone)
 xx=x+side*.022
 cube('thin carved inside bead',xx-.017,xx+.017,56.66,56.695,zbase+.04,spring+.014,edge)
for j in range(11):
 start=math.pi*j/11+.014; stop=math.pi*(j+1)/11-.014
 def arc(r0,h,a,b):return [(cx+r0*math.cos(a+(b-a)*k/6),spring+h*math.sin(a+(b-a)*k/6)) for k in range(7)]
 prism('dressed archivolt voussoir %02d'%j,arc(r+.013,rise+.012,start,stop)+arc(r+.145,rise+.145,stop,start),56.589,56.679 if j!=5 else 56.698,stone if j%3 else edge)
cube('deep oak lower folio sill',cx-r-.02,cx+r+.02,56.401,56.711,29.758,29.827,oak)
for j,z in enumerate((30.20,30.57)):
 cube('fitted folio shelf '+str(j+1),cx-r+.021,cx+r-.021,56.402,56.634,z,z+.041,oak)
 for side in (-1,1):
  x=cx+side*(r-.14)
  cube('small brass shelf end stop',x-.08,x+.08,56.601,56.641,z+.04,z+.07,brass)
bpy.context.view_layer.update()
assert all(stamp(s.objects[n])==p for n,p in old.items() if n!=name)
retained=[[ray(*r) for r in qs] for qs in (back,flo,outside)]
assert retained==norms
newfront=[ray(*r) for r in front]
assert all(q and q[0].startswith(tag+' | sea-green blind back') and abs(q[1][1]-56.401)<.003 for q in newfront)
supports=[]
for z in (29.827,30.241,30.611):
 for x in (15.15,15.6,16.1,16.6,17.05):
  a=ray(x,56.53,z+.08,(0,0,-1))
  assert a and a[0].startswith(tag) and abs(a[1][2]-z)<.002
  supports.append(a)
qa=dict(stage='S281',area='Owner chamber behind the north crosshall',existing_other_objects_unchanged=len(old)-1,corridor_wall_face_probes_unchanged=len(back),bedroom_floor_and_approach_probes_unchanged=len(flo),outside_wall_probes_unchanged=len(outside),true_recess_depth_m=.199,clear_width_m=2.19,recess_hits=len(newfront),support_hits=len(supports),closed_new_meshes=len(c.objects))
(out/'qa.json').write_text(json.dumps(qa,sort_keys=True,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print(json.dumps(qa))
