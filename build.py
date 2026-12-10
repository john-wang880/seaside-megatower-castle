"""S292: real bedrock slope geometry and rooted angular talus on the southeast cove."""
import bpy,bmesh,sys,json,math,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);sc=bpy.context.scene
bpy.context.view_layer.update()
TN=('V002 | western headland with solid rock shore','V008 | coastal rock blades locally excavated for approach','V010 | headland with local stair-edge clearance')
T=[sc.objects[n] for n in TN]
def sig(o):return (o.data.as_pointer() if o.data else None,tuple(tuple(v) for v in o.matrix_world),o.hide_render,o.hide_get())
stable={o.name:sig(o) for o in sc.objects if o not in T[1:]};assert len(stable)==13374
VV=[[o.matrix_world@v.co for v in o.data.vertices] for o in T]
FF=[[tuple(p.vertices) for p in o.data.polygons] for o in T]
def trees(P):return [BVHTree.FromPolygons(v,f) for v,f in zip(P,FF)]
before=trees(VV)
def H(B,x,y):
 p=[b.ray_cast(Vector((x,y,70)),Vector((0,0,-1)),90)[0] for b in B]
 return max([q.z for q in p if q]+[-12.])
def sm(t):
 t=max(0.,min(t,1.));return t*t*(3.-2.*t)
def shape(x,y,z):
 # Three overlapping flow lobes join at the foot, below the preserved crest.
 v=sm((-21.5-y)/3.)*sm((y+39.4)/3.)
 if not v:return 0.
 side=sm((x-63.4)/4.)*sm((93.8-x)/4.)
 if not side:return 0.
 fl=max(0,min(1,(-y-23.)/15.))
 uv=[(69.2-1.9*fl,1.21),(77.5+1.1*fl,1.60),(86.6+1.6*fl,1.27)]
 lobes=sum(a*math.exp(-((x-c)/(2.+2.50*fl))**2) for c,a in uv)
 lower=sm((z-3.4)/2.25);upper=sm((25.5-z)/3.)
 w=.94+.11*math.sin(.72*x+.53*y)+.075*math.cos(1.37*x-1.85*y)
 return side*v*lower*upper*lobes*w
def material(n,c,rough=.91):
 m=bpy.data.materials.new('S292 | '+n);m.diffuse_color=(*c,1);m.roughness=rough;m.use_nodes=True
 nn=m.node_tree.nodes;links=m.node_tree.links;p=nn.get('Principled BSDF');p.inputs['Roughness'].default_value=rough
 no=nn.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3.7;no.inputs['Detail'].default_value=4.0
 r=nn.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=tuple(k*.58 for k in c)+(1,);r.color_ramp.elements[1].color=tuple(k*1.28 for k in c)+(1,)
 links.new(no.outputs['Fac'],r.inputs[0]);links.new(r.outputs[0],p.inputs['Base Color'])
 bu=nn.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.17;bu.inputs['Strength'].default_value=.4;links.new(no.outputs['Fac'],bu.inputs['Height']);links.new(bu.outputs[0],p.inputs['Normal'])
 return m
mats=[material('grey shattered slate',(.293,.318,.311)),material('honeyed oxidised seams',(.45,.343,.215)),material('lichen dark debris',(.235,.257,.19))]
changes=[{} for _ in T]
for j,o in enumerate(T[1:],1):
 inv=o.matrix_world.inverted()
 for i,p in enumerate(VV[j]):
  x,y,z=p
  if not (63.4<x<93.8 and -39.4<y<-21.5 and 3.4<z<25.5):continue
  g=H(before,x,y)
  if g-z>.85:continue
  d=shape(x,y,g)
  if d<.032:continue
  o.data.vertices[i].co=inv@Vector((x,y,z+d));changes[j][i]=d
 o.data.update()
 assert len(changes[j])>65,(j,len(changes[j]))
newV=[[o.matrix_world@v.co for v in o.data.vertices] for o in T]
assert FF==[[tuple(p.vertices) for p in o.data.polygons] for o in T]
assert all((p-q).length<.0001 for j in range(3) for i,(p,q) in enumerate(zip(VV[j],newV[j])) if i not in changes[j])
after=trees(newV);decor=[0,0,0]
for j,o in enumerate(T[1:],1):
 k=len(o.data.materials)
 for m in mats:o.data.materials.append(m)
 for p in o.data.polygons:
  d=sum(changes[j].get(i,0) for i in p.vertices)/len(p.vertices)
  if d<.21:continue
  x,y=[sum(newV[j][i][u] for i in p.vertices)/len(p.vertices) for u in (0,1)]
  q=math.sin(y*1.06+x*.24)+.48*math.sin(x*.86-y*.61)
  l=1 if q>.83 and d>.49 else 2 if q<-.63 and d<.97 else 0
  p.material_index=k+l;decor[l]+=1
assert min(decor)>12,decor
c=bpy.data.collections.new('S292 | Southeast cove rooted slate scree');sc.collection.children.link(c)
r=random.Random(292);centres=[];roots=0
for trial in range(1500):
 x=r.uniform(64.7,91.5);y=r.uniform(-36.8,-24.9)
 z=H(after,x,y);a0=H(before,x,y)
 if z-a0<.34 or min(z,22-z)<3.1:continue
 a=r.uniform(.42,1.30);b=r.uniform(.24,.68)
 if any(math.hypot(x-xx,y-yy)<a+rr*.82 for xx,yy,rr in centres):continue
 phi=r.uniform(-.5,.45);k=r.randint(6,8)
 d=[]
 for i in range(k):
  t=math.pi*2*i/k+.12*r.uniform(-1,1);u=a*math.cos(t)*r.uniform(.82,1.1);v=b*math.sin(t)*r.uniform(.83,1.12)
  X=x+u*math.cos(phi)-v*math.sin(phi);Y=y+u*math.sin(phi)+v*math.cos(phi)
  d.append((X,Y,H(after,X,Y)))
 if min(p[2] for p in d)<2.7 or max(p[2] for p in d)-min(p[2] for p in d)>2.45:continue
 top=r.uniform(.20,.76);v=[]
 for ring in range(3):
  for X,Y,G in d:
   s=(.85,1,.63)[ring];u=x+(X-x)*s;w=y+(Y-y)*s;h=H(after,u,w)
   v.append((u,w,h+(-.26,-.045,top*r.uniform(.55,1.02))[ring]))
 assert all(p[2]<H(after,p[0],p[1])-.20 for p in v[:k]);roots+=k
 v.extend(((x,y,z-.26),(x,y,z+top*.84)))
 f=[(3*k,(i+1)%k,i) for i in range(k)]+[(3*k+1,2*k+i,2*k+(i+1)%k) for i in range(k)]
 for rr in range(2):
  for i in range(k):
   u=rr*k+i;w=rr*k+(i+1)%k;f.extend(((u,w,w+k),(u,w+k,u+k)))
 m=bpy.data.meshes.new(f'S292 | rooted split slate {len(centres)+1:02}');m.from_pydata(v,[],f);m.update()
 bm=bmesh.new();bm.from_mesh(m);assert all(e.is_manifold for e in bm.edges)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 assert bm.calc_volume(signed=True)>1e-4
 bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(m.name,m);c.objects.link(o)
 m.materials.append(mats[(len(centres)*13)%7//3]);centres.append((x,y,a))
 if len(centres)==44:break
assert len(centres)==44
outer=shift=shore=crest=0;peak=0.
for i in range(115):
 for j in range(99):
  x=50+i*.48;y=-49+j*.38;a,b=H(before,x,y),H(after,x,y)
  outside=x<62 or x>95 or y<-40.5 or y>-20.0
  if outside:assert abs(b-a)<.015,(x,y,a,b);outer+=1
  if a<2:assert abs(b-a)<.018,(x,y,a,b);shore+=1
  if a>26.7:assert abs(b-a)<.018,(x,y,a,b);crest+=1
  if b-a>.15:shift+=1;peak=max(peak,b-a)
assert shift>500 and crest>500 and shore>500 and outer>2200 and 1.<peak<2.4,(shift,crest,shore,outer,peak)
bpy.context.view_layer.update()
assert all(sig(sc.objects[n])==v for n,v in stable.items())
qa=dict(stage='S292',previous_other_objects_unchanged=len(stable),new_rooted_slate_meshes=len(centres),rooted_base_vertex_checks=roots,changed_vertices=[len(changes[1]),len(changes[2])],changed_slope_samples=shift,unchanged_boundary_samples=outer,unchanged_sea_level_and_foot_samples=shore,unchanged_upper_crest_samples=crest,max_deposition_height_m=round(peak,3),material_faces=decor,old_terrain_topology_retained=True)
(out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False);print(qa)
