"""S288: one continuous wave-cut shelf with two retained rock basins."""
import bpy,sys,math,json,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene
bpy.context.view_layer.update()
def sig(o):return (o.data.as_pointer() if o.data else None,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_get())
old={o.name:sig(o) for o in s.objects};assert len(old)==13279
terr=s.objects['V002 | western headland with solid rock shore']
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
native=tree(terr)
def height(t,x,y):
 p=t.ray_cast(Vector((x,y,60)),Vector((0,0,-1)),100)[0]
 return p.z if p else -99
def mesh(name,V,F,M,C):
 a=bpy.data.meshes.new(name);a.from_pydata(V,[],F);a.update()
 for m in M:a.materials.append(m)
 for p,k in zip(a.polygons,C):p.material_index=k
 o=bpy.data.objects.new(name,a);co.objects.link(o);return o
def mat(n,c,r,water=False):
 m=bpy.data.materials.new('S288 | '+n);m.diffuse_color=(*c,1);m.use_nodes=True;m.roughness=r
 nodes=m.node_tree.nodes;links=m.node_tree.links;p=nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=r
 p.inputs['Base Color'].default_value=(*c,1)
 tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=8 if not water else 3
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32 if not water else .15;bump.inputs['Distance'].default_value=.07
 links.new(tex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p.inputs['Normal'])
 if not water:
  ramp=nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(*(v*.57 for v in c),1);ramp.color_ramp.elements[1].color=(*(v*1.36 for v in c),1)
  links.new(tex.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],p.inputs['Base Color'])
 return m
co=bpy.data.collections.new('S288 | Southwest tidal shelf');s.collection.children.link(co)
rocks=[mat('old olive grey slate',(.28,.31,.27),.94),mat('dark water-polished slate',(.16,.203,.185),.78),mat('pale fracture seam',(.36,.368,.313),.91),mat('dark laminated wall',(.19,.23,.211),.91)]
water=mat('clear retained brine',(.05,.31,.28),.22,True)
pools=[(-280.8,-155.3,2.55,4.0,.30),(-279.5,-146.8,2.10,2.85,.46)]
loX,loY=-287.,-168.5;nx,ny=65,105;step=.28
def f(x,y):
 z=1.30+.10*math.sin(y*.58+x*.9)+.078*math.sin(y*1.28-x*.47)+.035*math.cos(y*3.9+x*2.4)
 z+=.35*math.exp(-((x+271.6)/2.6)**2)
 for a,b,rx,ry,w in pools:
  v=(x-a)/rx; u=(y-b)/ry
  q=math.hypot(v+.16*math.sin(u*3.4),u+.12*math.sin(v*3.5))
  q*=1+.13*math.sin(math.atan2(u,v)*3)+.085*math.cos(math.atan2(u,v)*5)
  z-=1.96*max(0,1-q*q)**1.36
 return z
def footprint(x,y):
 v=(x+278.4-.35*math.sin((y+153)*.29))/6.65;u=(y+153)/13.3
 return v*v+u*u < 1+.15*math.sin(y*.48)+.13*math.cos(y*.79+x*.65)+.060*math.sin(y*1.8)
# Grid vertices shared by the connected cap; boundary only is extruded.
V=[];F=[];C=[];index={};edges={}
def point(i,j):
 if (i,j) not in index:
  x,y=loX+i*step,loY+j*step;index[i,j]=len(V);V.append((x,y,f(x,y)))
 return index[i,j]
for j in range(ny):
 for i in range(nx):
  x,y=loX+(i+.5)*step,loY+(j+.5)*step
  if not footprint(x,y):continue
  Q=[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)]
  for a,b in zip(Q,Q[1:]+Q[:1]):
   if (b,a) in edges:edges.pop((b,a))
   else:edges[a,b]=True
  z=f(x,y)
  F.append(Q);C.append(1 if z<1.01 else (2 if math.sin((x+y*.24)*2.4+1.2*math.sin(y*.29))>.91 and math.sin(y*.94+x*.41)>.03 else 0))
# Relax only the outside edge to remove pixel steps, keeping the internal basin mesh intact.
adj={}
for a,b in edges:
 adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
for _ in range(5):
 res={}
 for i,ns in adj.items():
  if len(ns)!=2:continue
  j,k=ns; x,y,z=V[i]
  u=.52*x+.24*(V[j][0]+V[k][0]);v=.52*y+.24*(V[j][1]+V[k][1])
  res[i]=(u,v,f(u,v))
 for i,p in res.items():V[i]=p
n=len(V);top=[q[:] for q in F]
V.extend([(x,y,-3.5) for x,y,z in V]);F.extend([[n+q for q in reversed(Q)] for Q in top]);C.extend([3]*len(top))
for a,b in edges:F.append([b,a,a+n,b+n]);C.append(3)
shelf=mesh('S288 | Continuous wave-cut slate and real incised basins',V,F,rocks,C)
for p in list(shelf.data.polygons)[:len(top)]:p.use_smooth=True
bm=bmesh.new();bm.from_mesh(shelf.data);assert all(e.is_manifold for e in bm.edges);bm.free()
# Clip the water at the actual triangles of each basin. No water outside walls.
areas=[]
for k,(x0,y0,rx,ry,w) in enumerate(pools):
 P=[];G=[];ix={}
 def vtx(p):
  key=tuple(round(x,6) for x in p)
  if key not in ix:ix[key]=len(P);P.append(p)
  return ix[key]
 def clip(T):
  u=[]
  for a,b in zip(T,T[1:]+T[:1]):
   if a[2]<w:u.append((a[0],a[1],w))
   if (a[2]<w)!=(b[2]<w):
    t=(w-a[2])/(b[2]-a[2]);u.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),w))
  return u
 for Q in top:
  a,b,c,d=[V[i] for i in Q]
  for T in ([a,b,c],[a,c,d]):
   if abs(T[0][0]-x0)>rx+.5 or abs(T[0][1]-y0)>ry+.5:continue
   A=clip(T)
   if len(A)>2:G.append([vtx(p) for p in A])
 for x,y,z in P: assert min(math.hypot(x-V[i][0],y-V[i][1]) for i in adj)>.35
 o=mesh(f'S288 | Retained tidal basin water {k+1}',P,G,[water],[0]*len(G))
 area=sum(p.area for p in o.data.polygons);assert 3<area<24,area;areas.append(round(area,3))
 assert min(w-height(native,x,y) for x,y,_ in P)>.13,(k,min(w-height(native,x,y) for x,y,_ in P))
bpy.context.view_layer.update()
t=tree(shelf);checks=[]
for a,b,rx,ry,w in pools:
 z=height(t,a,b);assert .65<w-z<1.4,(a,b,z,w)
 rim=[]
 for j in range(72):
  th=math.tau*j/72; x=a+rx*math.cos(th)*1.13;y=b+ry*math.sin(th)*1.13
  rim.append(height(t,x,y))
 assert min(rim)>w+.12,(min(rim),w)
 checks.append(dict(center=[a,b],bed=round(z,5),level=w,rim_min=round(min(rim),5),rim_samples=len(rim)))
joints=0;seaward=0
for (x,y,z) in V[:n]:
 g=height(native,x,y)
 if -2.6<g<z-.08 and x>-275.8:joints+=1
 if g< -3.6 and z>.9:seaward+=1
assert joints>140 and seaward>500,(joints,seaward)
assert all(sig(s.objects[k])==v for k,v in old.items())
d=dict(stage='S288',unchanged_objects=len(old),closed_rock_meshes=1,water_surfaces=2,terrain_overlap_top_vertices=joints,emergent_offshore_vertices=seaward,water_area_m2=areas,basins=checks)
(out/'qa.json').write_text(json.dumps(d,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False);print(d)
