"""S279: stone and lapis ceiling lantern gallery for the upper watch stair landing."""
import sys, json, math
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]); out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
tag='S279 | Watch stair lantern landing'
def cast(x,y,z,d):
 ok,p,no,i,o,M=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector(d),distance=5)
 return (o.name,tuple(round(v,6) for v in p)) if ok else None
def stamp(o):
 return (o.as_pointer(),o.data.as_pointer() if o.data else 0,tuple(tuple(r) for r in o.matrix_world),o.hide_render)
old={o.name:stamp(o) for o in s.objects}
floor=[(40.3+i*.12,58.29+j*.12,47.1,(0,0,-1)) for i in range(32) for j in range(11)]
travel=[(40.11,58.33+j*.10,45.9+k*.22,(1,0,0)) for j in range(13) for k in range(10)]
up=[(40.34+i*.12,58.3+j*.12,47.4,(0,0,1)) for i in range(32) for j in range(11)]
base_floor=[cast(*r) for r in floor];base_travel=[cast(*r) for r in travel];base_up=[cast(*r) for r in up]
assert all(v and abs(v[1][2]-45.8)<.01 for v in base_floor)
assert all(v and v[1][2]>=48.49 for v in base_up)
c=bpy.data.collections.new(tag);s.collection.children.link(c)
def mat(name,color):
 m=bpy.data.materials.new(tag+' | '+name);m.diffuse_color=(*color,1);return m
light=mat('pale oyster limestone',(.67,.57,.42));sand=mat('warm edge limestone',(.47,.37,.25));blue=mat('glazed indigo recess',(.042,.13,.205));bronze=mat('aged copper edging',(.48,.24,.082));glass=mat('warm oil glass',(.96,.64,.19))
def solid(name, rings, material):
 k=len(rings[0]);verts=[v for row in rings for v in row]
 faces=[tuple(reversed(range(k))),tuple(range((len(rings)-1)*k,len(rings)*k))]
 for i in range(len(rings)-1):
  for j in range(k):
   a=i*k+j;b=i*k+(j+1)%k;faces.append((a,b,b+k,a+k))
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces)
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-8,name
 bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new(tag+' | '+name,mesh);c.objects.link(o);mesh.materials.append(material);return o
def box(name,x0,x1,y0,y1,z0,z1,m,corner=.015):
 r=min(corner,(x1-x0)*.2,(y1-y0)*.2)
 poly=[(x0+r,y0),(x1-r,y0),(x1,y0+r),(x1,y1-r),(x1-r,y1),(x0+r,y1),(x0,y1-r),(x0,y0+r)]
 return solid(name,[[(x,y,z) for x,y in poly] for z in (z0,z1)],m)
box('continuous ceiling liner',40.22,44.16,58.23,59.57,48.56,48.681,light)
for iy,y in enumerate((58.25,59.49)):
 box('long stone bearing rail '+str(iy),40.24,44.14,y,y+.06,48.37,48.57,sand)
 box('continuous gilded fillet '+str(iy),40.27,44.11,y+.015,y+.042,48.354,48.38,bronze)
for i,x in enumerate((40.3,41.08,41.86,42.64,43.42,44.12)):
 rings=[]
 for j in range(17):
  y=58.28+(59.54-58.28)*j/16; t=(j-8)/8
  z=48.49-.15*t*t
  rings.append([(x-.034,y,z),(x+.034,y,z),(x+.05,y,z+.04),(x+.05,y,48.58),(x-.05,y,48.58),(x-.05,y,z+.04)])
 solid('shallow dressed cross rib '+str(i+1),rings,sand)
 if i==5:continue
 xc=x+.39
 box('lapis inset '+str(i+1),x+.085,x+.69,58.37,59.45,48.531,48.565,blue)
 for cy in (58.48,59.34):
  box('coffer bronze lantern surround',xc-.105,xc+.105,cy-.14,cy+.14,48.495,48.544,bronze)
  box('coffer warm oil glass',xc-.07,xc+.07,cy-.1,cy+.1,48.472,48.513,glass)
 if i in (0,2,4):
  d=bpy.data.lights.new(tag+' | shielded amber light','AREA');d.energy=45;d.shape='DISK';d.size=.42;d.color=(1.0,.77,.50)
  o=bpy.data.objects.new(d.name,d);c.objects.link(o);o.location=(xc,58.91,48.44)
bpy.context.view_layer.update()
assert all(stamp(bpy.data.objects[n])==v for n,v in old.items())
assert [cast(*r) for r in floor]==base_floor
assert [cast(*r) for r in travel]==base_travel
up_new=[cast(*r) for r in up]
changed=[v for b,v in zip(base_up,up_new) if b!=v]
assert len(changed)>310 and all(v and v[0].startswith(tag) and v[1][2]>=48.33 for v in changed)
qa=dict(stage='S279',area='Upper watch stair turning landing',original_objects_unchanged=len(old),floor_probes_unchanged=len(floor),horizontal_route_probes_unchanged=len(travel),ceiling_probes_updated=len(changed),lowest_ceiling_probe_m=min(v[1][2] for v in changed),floor_z_m=45.8,new_closed_parts=sum(o.type=='MESH' for o in c.objects),render_lights=sum(o.type=='LIGHT' for o in c.objects))
(out/'qa.json').write_text(json.dumps(qa,sort_keys=True,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
print(json.dumps(qa))
