"""S290: weather-cut forked drainage gully at the southern woodland's western edge."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene
bpy.context.view_layer.update()
T=s.objects['V002 | western headland with solid rock shore'];M=T.data
def sig(o):return (o.data.as_pointer() if o.data else None,tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_get())
old={o.name:sig(o) for o in s.objects if o!=T};assert len(old)==13313
A=T.matrix_world;I=A.inverted()
V=[A@p.co for p in M.vertices];F=[tuple(q.vertices) for q in M.polygons];S=[q.material_index for q in M.polygons]
def tree(V,F):return BVHTree.FromPolygons(V,F)
def H(T,x,y):
 p=T.ray_cast(Vector((x,y,60)),Vector((0,0,-1)),75)[0]
 return p.z if p else None
B=tree(V,F)
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def center(x):return -119+2.5*math.sin((x+201)/11)+.07*(x+201)
def fork(x):return center(x)+.43*max(0,-x-187)
def envelope(x):return smooth((x+214)/8)*smooth((-171-x)/7)
def width(x):return 4.0+1.1*math.sin((x+213)/8)**2
def changes(x,y):
 w=width(x);a=(y-center(x))/w;v=(y-fork(x))/3.1
 q=max(0,1-a*a)**1.65;f=max(0,1-v*v)**1.8* smooth((-x-187)/8)
 l=f+q-f*q
 return -1.74*envelope(x)*l,l
anchors=[]
def bbox(o):
 v=[o.matrix_world@Vector(k) for k in o.bound_box]
 return [min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]
for o in s.objects:
 if o==T or o.type!='MESH' or o.hide_render:continue
 lo,hi=bbox(o)
 if lo[0]>-168 or hi[0]<-217 or lo[1]>-98 or hi[1]<-130 or lo[2]>32 or hi[2]<2:continue
 # Exclude giant overlays from the vegetation footprint list; they have a separate slope/route check.
 if hi[0]-lo[0]>25 or hi[1]-lo[1]>25:continue
 x,y=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
 anchors.append((x,y,max(.85,max(hi[0]-lo[0],hi[1]-lo[1])*.5+.55),o.name))
AABB=lambda x,y:(-215<x<-170 and -132<y<-98)
D={}
for i,v in enumerate(V):
 x,y,z=v
 if not AABB(x,y) or z<4 or not (g:=H(B,x,y)) or abs(g-z)>.006:continue
 d,_=changes(x,y)
 if not d:continue
 g=min([math.hypot(x-xx,y-yy)-rr for xx,yy,rr,_ in anchors]+[30])
 d*=smooth(g/1.5)
 if d<-.018:D[i]=d
assert len(D)>=20,len(D)
for i,d in D.items():
 p=V[i];M.vertices[i].co=I@Vector((p.x,p.y,p.z+d))
M.update();bpy.context.view_layer.update()
W=[A@p.co for p in M.vertices]
assert all((p-q).length<1e-5 for i,(p,q) in enumerate(zip(V,W)) if i not in D)
assert all(abs(v.x-q.x)<3e-5 and abs(v.y-q.y)<3e-5 for v,q in zip(V,W))
assert [tuple(q.vertices) for q in M.polygons]==F
C=tree(W,F)
colors=[('damp shale course',(.23,.255,.218)),('rain-scoured grey slate',(.35,.36,.302)),('lichen along the gully shoulders',(.288,.315,.191))]
idx=[]
for n,c in colors:
 a=bpy.data.materials.new('S290 | '+n);a.use_nodes=True;a.diffuse_color=(*c,1);a.roughness=.92
 nd=a.node_tree.nodes;l=a.node_tree.links;p=nd.get('Principled BSDF');p.inputs['Roughness'].default_value=.92
 noise=nd.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5.3;noise.inputs['Detail'].default_value=4
 r=nd.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=tuple(.53*b for b in c)+(1,);r.color_ramp.elements[1].color=tuple(1.34*b for b in c)+(1,)
 l.new(noise.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
 e=nd.new('ShaderNodeBump');e.inputs['Distance'].default_value=.24;e.inputs['Strength'].default_value=.37;l.new(noise.outputs['Fac'],e.inputs['Height']);l.new(e.outputs['Normal'],p.inputs['Normal'])
 idx.append(len(M.materials));M.materials.append(a)
cnt=[0,0,0]
for f in M.polygons:
 n=len(f.vertices);power=sum(-D.get(i,0.) for i in f.vertices)/n
 if power<.12:continue
 u,v=(sum(W[k][i] for k in f.vertices)/n for i in (0,1))
 m=2 if power<.42 else 1 if math.sin(u*.63+v*.97)>.25 else 0
 f.material_index=idx[m];cnt[m]+=1
assert min(cnt)>=5,cnt
out_checks=[];modified=[];protected=[]
for r in range(114):
 for j in range(78):
  x,y=-228+r*.58,-137+j*.55;p,q=H(B,x,y),H(C,x,y)
  if p is None or q is None:continue
  d=q-p
  if x<-220 or x>-166 or y<-130 or y>-98:
   assert abs(d)<.008,(x,y,d);out_checks.append(d)
  if d<-.12:modified.append((x,y,d,q))
# Ground along the woodland bypass and paths to its east must keep its elevations.
for x in range(-141,-110,2):
 for y in range(-156,-104,2):
  p,q=H(B,x,y),H(C,x,y)
  if p is not None and q is not None:assert abs(p-q)<.001;protected.append((x,y,p))
for x,y,rr,n in anchors:
 for u,v in [(x,y),(x+.28,y),(x,y+.28),(x-.28,y),(x,y-.28)]:
  p,q=H(B,u,v),H(C,u,v)
  if p is not None and q is not None:assert abs(p-q)<.13,(n,u,v,p,q)
branches=[]
for a,l in [('main',center),('upper',fork)]:
 pp=[]
 for ix in range(-205,-176,2):
  y=l(ix);u,v=H(B,ix,y),H(C,ix,y)
  if u is not None and v is not None:pp.append([ix,round(y,5),round(v,5),round(v-u,5)])
 assert sum(p[3]<-.23 for p in pp)>=5,(a,pp)
 branches.append(pp)
assert len(modified)>300 and len(out_checks)>1200 and len(protected)>300
assert all(sig(s.objects[n])==v for n,v in old.items())
m=dict(stage='S290',prior_nonterrain_objects_unchanged=len(old),vertically_sculpted_vertices=len(D),old_terrain_topology_preserved=True,old_terrain_vertices=len(V),outside_checks=len(out_checks),changed_ground_probes=len(modified),route_probes=len(protected),vegetation_or_fixture_footprints=len(anchors),material_faces=cnt,branch_probes=branches,
deepest_probes=[[round(v,6) for v in p] for p in sorted(modified,key=lambda k:k[2])[:32]])
(out/'qa.json').write_text(json.dumps(m,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True,relative_remap=False);print({k:v for k,v in m.items() if 'probes' not in k or type(v)==int})
