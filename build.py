"""S291: two barrel-vaulted timber berth canopies in the tower watch relief chamber."""
import bpy, bmesh, json, math, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]); s=bpy.context.scene
bpy.context.view_layer.update()
def sig(o):return (o.data.as_pointer() if o.data else None,tuple(tuple(r) for r in o.matrix_world),o.hide_get(),o.hide_render)
old={o.name:sig(o) for o in s.objects}
assert len(old)==13314
c=bpy.data.collections.new('S291 | paired vaulted watch-relief berth canopies');s.collection.children.link(c)
def material(name,rgb,rough):
 m=bpy.data.materials.new('S291 | '+name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links; p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=rough
 t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=11;t.inputs['Detail'].default_value=3
 r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=tuple(.63*k for k in rgb)+(1,);r.color_ramp.elements[1].color=tuple(min(1,1.2*k) for k in rgb)+(1,)
 l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
 return m
oak=material('oiled smoked oak',(.23,.109,.05),.57)
teal=material('blue-green painted underside',(.083,.294,.28),.72)
green=material('alternating darker painted boards',(.067,.24,.223),.76)
brass=material('worn golden bronze',(.61,.32,.095),.4)
def solid(name,v,f,mat):
 m=bpy.data.meshes.new('S291 | '+name);m.from_pydata(v,[],f);m.update()
 bm=bmesh.new();bm.from_mesh(m)
 assert all(e.is_manifold for e in bm.edges)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert bm.calc_volume(signed=True)>1e-7
 bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(m.name,m);c.objects.link(o);m.materials.append(mat);return o
def prism(name,section,y0,y1,mat):
 n=len(section);v=[(x,y,z) for y in (y0,y1) for x,z in section]
 return solid(name,v,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
def rect(name,x0,x1,y0,y1,z0,z1,mat):
 return prism(name,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,mat)
def arch(cx,q): return 48.23+.62*math.sqrt(max(0,1-q*q)),cx+.76*q
def band(name,cx,q0,q1,y0,y1,d,t,mat):
 Q=[q0+(q1-q0)*i/20 for i in range(21)]
 poly=[(arch(cx,q)[1],arch(cx,q)[0]+d+t) for q in Q]+[(arch(cx,q)[1],arch(cx,q)[0]+d) for q in reversed(Q)]
 return prism(name,poly,y0,y1,mat)
for k,x in enumerate((30,32.30),1):
 y0,y1=52.16,54.36
 for j in range(13):
  a=-1+2*j/13;b=-1+2*(j+1)/13
  band(f'bay {k} curved board {j+1}',x,a+.0008,b-.0008,y0,y1,.065,.066,teal if j%4 else green)
 for j,y in enumerate((52.19,53.21,54.30)):
  band(f'bay {k} engraved transverse oak rib {j+1}',x,-1,1,y-.064,y+.064,-.043,.145,oak)
  if j==2:band(f'bay {k} bronze front edge',x,-.985,.985,y+.064,y+.078,-.019,.048,brass)
 for side in (-1,1):
  u=x+side*.716
  rect(f'bay {k} spring rail {side}',u-.062,u+.062,52.14,54.42,48.145,48.39,oak)
  for j,(y,z0) in enumerate(((52.37,49.70),(54.34,49.35))):
   rect(f'bay {k} hanging tie {side} {j}',u-.045,u+.045,y-.043,y+.043,48.35,z0,oak)
   rect(f'bay {k} tie head {side} {j}',u-.075,u+.075,y-.07,y+.07,z0-.10,z0,oak)
   rect(f'bay {k} lower metal collar {side} {j}',u-.064,u+.064,y-.062,y+.062,48.34,48.405,brass)
bpy.context.view_layer.update()
def tree(objs):
 v=[];f=[]
 for o in objs:
  off=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices)
  f.extend(tuple(off+i for i in p.vertices) for p in o.data.polygons)
 return BVHTree.FromPolygons(v,f)
B=tree(c.objects)
coverage=0;walking=0;bedspace=[]
for x in (30,32.3):
 for i in range(19):
  for j in range(23):
   p=B.ray_cast(Vector((x-.452+i*.0502,52.27+j*.090,46.60)),Vector((0,0,1)),6)[0]
   assert p and 48.60<p.z<49.03,(x,i,j,p);coverage+=1;bedspace.append(p.z-46.55)
for i in range(29):
 for j in range(87):
  x=30.80+.025*i;y=51.67+j*.034
  assert B.ray_cast(Vector((x,y,45.82)),Vector((0,0,1)),3.85)[0] is None,(x,y)
  walking+=1
for i in range(29):
 for j in range(87):
  assert B.ray_cast(Vector((30.56+.049*i,51.67+j*.034,45.82)),Vector((0,0,1)),2.30)[0] is None
  walking+=1
for o in c.objects:
 vv=[o.matrix_world@p.co for p in o.data.vertices]
 assert min(p.z for p in vv)>=48.14 and max(p.z for p in vv)<=49.701
 assert min(p.y for p in vv)>=52.12 and max(p.y for p in vv)<=54.43
# Supports end at the existing slab south and the existing cross beam north.
def existing_bbox(name):
 o=s.objects[name];return [o.matrix_world@Vector(v) for v in o.bound_box]
assert abs(min(p.z for p in existing_bbox('S91 | watch ceiling'))-49.70)<.001
assert abs(min(p.z for p in existing_bbox('S91 | ceiling bearing beam'))-49.35)<.001
assert all(sig(s.objects[n])==v for n,v in old.items())
qa=dict(stage='S291',previous_objects_unchanged=len(old),new_closed_meshes=len(c.objects),bed_coverage_probes=coverage,central_passage_clearance_probes=walking,min_clearance_above_pillow_m=round(min(bedspace),3),original_access_and_transom_untouched=True,pair_length_m=2.2,bay_span_m=1.52)
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False)
print(qa)
