"""S301: stone rib bays and shielded waymark lights in the western bridgehead passage."""
import bpy,bmesh,math,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path(sys.argv[-1]);s=bpy.context.scene
def snap(o):
 return (o.data.name if o.data else None,tuple(tuple(r) for r in o.matrix_world),o.hide_render)
old={o.name:snap(o) for o in bpy.data.objects};assert len(old)==13814
wall=bpy.data.objects['V007 | western stonework with actual bridgehead passage']
floor=bpy.data.objects['V007 | continuous stone passage threshold']
def tree(obs):
 v=[];f=[]
 for o in obs:
  n=len(v);v.extend(o.matrix_world@x.co for x in o.data.vertices);f.extend(tuple(n+i for i in p.vertices) for p in o.data.polygons)
 return BVHTree.FromPolygons(v,f)
bwall=tree([wall]);bfloor=tree([floor])
def hit(b,p,d):return b.ray_cast(Vector(p),Vector(d),15)[0]
def mat(n,c,m=0):
 o=bpy.data.materials.new('S301 | '+n);o.diffuse_color=(*c,1);o.use_nodes=True
 b=o.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=.84 if m==0 else .46
 if n=='amber milk glass':
  b.inputs['Emission Color'].default_value=(1.,.43,.083,1);b.inputs['Emission Strength'].default_value=1.8
 return o
stone=[mat(n,c) for n,c in [('pale dressed limestone',(.52,.485,.373)),('silver limestone',(.43,.447,.402)),('honey limestone',(.54,.467,.323)),('deep shadow grout slate',(.162,.204,.213)),('blue green ceramic',(.074,.271,.267))]]
bronze=mat('patinated bronze',(.22,.135,.063),.64);glass=mat('amber milk glass',(.96,.51,.15))
C=bpy.data.collections.new('S301 | Western passage rib bays and waymarks');s.collection.children.link(C)
mesh=[]
def solid(label,v,f,m):
 q=bpy.data.meshes.new('S301 | '+label);q.from_pydata(v,[],f);q.materials.append(m)
 b=bmesh.new();b.from_mesh(q);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));assert all(e.is_manifold for e in b.edges);assert abs(b.calc_volume())>1e-7;q.clear_geometry();b.to_mesh(q);b.free()
 o=bpy.data.objects.new(q.name,q);C.objects.link(o);mesh.append(o);return o
def sweep(label,sections,m):
 n=len(sections[0]);v=[p for r in sections for p in r];N=len(sections)
 f=[tuple(reversed(range(n))),tuple(range((N-1)*n,N*n))]
 for k in range(N-1):
  for i in range(n):
   a=k*n+i;b=k*n+(i+1)%n;f.append((a,b,b+n,a+n))
 return solid(label,v,f,m)
def box(n,x0,x1,y0,y1,z0,z1,m):
 return sweep(n,[[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)] for x in (x0,x1)],m)
def arc(name,x,w,Ri,Ti,Ro,To,a,b,m,steps=5):
 sec=[]
 for j in range(steps+1):
  t=a+(b-a)*j/steps;c=math.cos(t);h=math.sin(t)
  sec.append([(x-w/2,38+Ri*c,29.05+Ti*h),(x+w/2,38+Ri*c,29.05+Ti*h),(x+w/2,38+Ro*c,29.05+To*h),(x-w/2,38+Ro*c,29.05+To*h)])
 return sweep(name,sec,m)
xs=(-69.80,-67.0,-64.1,-58.8)
support=0
for k,x in enumerate(xs):
 for side in (-1,1):
  yy=hit(bwall,(x,38,28.5),(0,side,0))
  assert abs(abs(yy.y-38)-2.2)<.025
  yw=38+side*2.29;yi=38+side*1.976
  for a,b,R,W in ((27.385,27.62,1.925,.54),(27.62,28.92,1.976,.41),(28.92,29.065,1.946,.50)):
   box(f'bay {k+1} {side:+} pier course {a:.3f}',x-W/2,x+W/2,min(yw,38+side*R),max(yw,38+side*R),a,b,stone[0 if W>.41 else 1])
  assert abs(hit(bfloor,(x,yi,28.0),(0,0,-1)).z-27.4)<.035
  support+=1
 for j in range(13):
  q=math.pi/13;a=j*q+.006;b=(j+1)*q-.006
  arc(f'bay {k+1} shaped voussoir {j+1}',x,.38 if j!=6 else .45,2.00 if j!=6 else 1.98,1.80 if j!=6 else 1.78,2.29,2.075,a,b,stone[(j*2+k)%3])
  for aa in (a,(a+b)/2,b):
   y=38+2.0*math.cos(aa);z=29.05+1.8*math.sin(aa)
   r=hit(bwall,(x,y,z),(0,math.cos(aa),math.sin(aa)))
   assert r and .02<(r-Vector((x,y,z))).length<.34
   support+=1
 for e in (-1,1):
  arc(f'bay {k+1} teal inlaid edge {e:+}',x+e*.212,.041,2.059,1.843,2.29,2.075,.021,math.pi-.021,stone[4],26)
 # Shielded waymark only on outer piers of alternating bays, leaving the corridor center clear.
 if k in (0,2):
  for side in (-1,1):
   def panel(n,x0,x1,a,b,z0,z1,m):
    y0,y1=sorted((38+side*a,38+side*b));return box(f'bay {k+1} {side:+} {n}',x+x0,x+x1,y0,y1,z0,z1,m)
   panel('bronze waymark cradle',-.135,.135,1.79,1.995,28.39,28.475,bronze)
   panel('luminous inset',-.087,.087,1.810,1.951,28.475,28.725,glass)
   for dx in (-.112,.112):panel('open shade bar',dx-.014,dx+.014,1.787,1.962,28.45,28.77,bronze)
   panel('overhanging light hood',-.147,.147,1.751,1.995,28.723,28.794,bronze)
   li=bpy.data.lights.new(f'S301 | bay {k+1} waymark glow {side:+}','POINT')
   li.energy=24;li.color=(1.,.64,.27);li.shadow_soft_size=.16
   lo=bpy.data.objects.new(li.name,li);lo.location=(x,38+side*1.64,28.57);C.objects.link(lo)
clear=tree(mesh)
checks=0
for i in range(151):
 x=-71.2+.092*i
 for j in range(17):
  y=36.34+.2075*j
  assert hit(clear,(x,y,27.405),(0,0,1)) is None or hit(clear,(x,y,27.405),(0,0,1)).z>=29.57,(x,y)
  checks+=1
for n,t in old.items():assert snap(bpy.data.objects[n])==t,n
assert len(mesh)==104,(len(mesh),len(C.objects))
q=dict(original_objects_preserved=len(old),new_closed_meshes=len(mesh),new_scene_point_lights=4,route_width_test_m=3.32,route_height_test_m=2.165,route_clearance_rays=checks,original_stone_bedding_and_floor_checks=support,rib_positions_x_m=list(xs))
(P/'qa.json').write_text(json.dumps(q,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'candidate.blend'),compress=True)
print(q)
