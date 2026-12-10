"""S280: three tapered dark slate spurs at the north headland."""
import sys, json, math
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
land=next(o for o in s.objects if o.name=='V002 | western headland with solid rock shore')
def bounds(o):
 vs=[o.matrix_world@Vector(v) for v in o.bound_box]
 return [(min(v[i] for v in vs),max(v[i] for v in vs)) for i in range(3)]
def stamp(o):
 return (o.data.as_pointer() if o.data else 0,tuple(tuple(r) for r in o.matrix_world),o.hide_render)
prior={o.name:stamp(o) for o in s.objects}
props=[]
for o in s.objects:
 if o.type not in ('MESH','CURVE') or o==land:continue
 (x0,x1),(y0,y1),(z0,z1)=bounds(o)
 if (x1-x0<65 and y1-y0<65 and x0<-145 and x1>-192 and y0<198 and y1>168 and z1>-3 and z0<10):
  props.append(o.name)
assert not any(any(t in n.lower() for t in ('trail','path','stair','road','walk','landing','bridge')) for n in props),props
def tree(o):
 vs=[o.matrix_world@v.co for v in o.data.vertices]
 return BVHTree.FromPolygons(vs,[p.vertices[:] for p in o.data.polygons])
rock=tree(land)
def zhit(b,x,y):
 p,*_=b.ray_cast(Vector((x,y,90)),Vector((0,0,-1)),120);return None if p is None else p.z
def down(x,y):return zhit(rock,x,y)
tag='S280 | North headland slate fingers'
col=bpy.data.collections.new(tag);s.collection.children.link(col)
def mat(n,rgb):
 m=bpy.data.materials.new(tag+' | '+n);m.diffuse_color=(*rgb,1);return m
mats=[mat('spray-dark foot',(.135,.157,.173)),mat('jointed blue grey slate',(.23,.263,.285)),mat('salt silver exposed bands',(.33,.37,.39)),mat('fractured lichen edge',(.39,.39,.333))]
# Sections: y, center x, half-span, ridge top.
sections=[
[(168.5,-183.7,5.3,4.1),(171.9,-183.6,5.1,4.7),(176.0,-184.2,4.5,4.2),(180.7,-184.9,4.15,3.25),(185.9,-186.3,3.4,2.55),(189.8,-186.0,2.1,1.85),(191.25,-185.6,.56,.99)],
[(169.0,-168.2,5.8,8.1),(172.0,-169.0,5.9,6.1),(177.4,-169.7,5.05,4.9),(182.35,-170.7,4.8,4.0),(187.4,-171.1,4.2,3.35),(192.0,-172.35,3.0,2.55),(195.65,-172.5,1.35,1.58),(197.0,-171.85,.48,.63)],
[(168.1,-154.8,4.6,5.1),(172.4,-155.0,4.65,4.6),(176.1,-154.0,4.1,3.55),(180.45,-153.7,3.45,2.9),(185.3,-154.65,2.5,2.1),(188.2,-155.4,1.45,1.35),(189.8,-155.75,.43,.48)]]
tally=[]
for ix,sec in enumerate(sections):
 rings=[]
 for j,(y,x,w,z) in enumerate(sec):
  d=.29*math.sin((ix*4+j)*1.73); f=min(1,w*.7)
  poly=[(-.78,-4.9),(.65,-5.03),(1.02,-2.04),(.91,z-.98*f),(.66,z-.31*f),(.21,z+.08*f),(-.11,z+.20*f),(-.57,z-.12*f),(-.88,z-.7*f),(-1.04,-1.98)]
  rings.append([(x+(t+d*.19)*w,y+.55*t*f,q+(d*f if q>-1 else 0)) for t,q in poly])
 k=len(rings[0]);v=[p for row in rings for p in row]; faces=[tuple(reversed(range(k)))];mi=[0]
 for j in range(len(rings)-1):
  for i in range(k):
   a=j*k+i;b=j*k+(i+1)%k
   if (j+i)%2==0:faces.extend([(a,b,b+k),(a,b+k,a+k)])
   else:faces.extend([(a,b,a+k),(b,b+k,a+k)])
   mi.extend(([0,0] if i in (0,1,8,9) else [2,1] if i in (2,7) else [3,2] if i==5 and j%3==0 else [1,2]))
 faces.append(tuple(range((len(rings)-1)*k,len(rings)*k)));mi.append(1)
 mesh=bpy.data.meshes.new(tag+' | tapered solid');mesh.from_pydata(v,[],faces)
 for m in mats:mesh.materials.append(m)
 for p,i in zip(mesh.polygons,mi):p.material_index=i
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>25
 volume=round(bm.calc_volume(),2);bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new(tag+' | '+('Outer', 'Central','Lee')[ix]+' slate spur',mesh);col.objects.link(o)
 own=tree(o); rooted,emerged=0,0
 for y in [sec[0][0]+.7*j for j in range(int((sec[-1][0]-sec[0][0])/.7))]:
  for x in [sec[0][1]-8+.5*j for j in range(32)]:
   a,b=down(x,y),zhit(own,x,y)
   if b is None:continue
   if a is not None and a>max(-1,b+.15):rooted+=1
   elif b>0.30 and (a is None or b>a+.2):emerged+=1
 assert rooted>=12 and emerged>=100,(ix,rooted,emerged)
 tally.append(dict(vertices=len(v),volume_m3=volume,embedded_probes=rooted,exposed_probes=emerged))
bpy.context.view_layer.update()
trees=[tree(o) for o in col.objects]
channels=[]
for x0 in (-177.3,-162.2):
 count=0
 for j in range(14):
  y=182+j*.49
  for off in (-.32,0,.32):
   x=x0+off-(y-182)*.055
   z=[zhit(t,x,y) for t in trees]
   if all(v is None or v<-.432 for v in z) and (down(x,y) is None or down(x,y)<-.432):count+=1
 assert count>=30,count
 channels.append(count)
assert all(stamp(bpy.data.objects[n])==p for n,p in prior.items())
qa=dict(stage='S280',segment='North headland intertidal slate spurs',sea_z=-.432,old_objects_unchanged=len(prior),open_gutter_probes=channels,existing_local_objects=len(props),spurs=tally)
(out/'qa.json').write_text(json.dumps(qa,indent=2,sort_keys=True)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print(json.dumps(qa))
