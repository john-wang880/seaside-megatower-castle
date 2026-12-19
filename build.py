"""S480 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S480 | '

def digest():
 h=hashlib.sha256()
 for o in sorted(S.objects,key=lambda p:p.name):
  if o.name.startswith(P):continue
  h.update((o.name+'\0'+o.type+'\0'+(o.data.name if o.data else '')+'\0').encode());h.update(struct.pack('<16d',*(a for r in o.matrix_world for a in r)));h.update(bytes([o.hide_render,o.hide_viewport,o.hide_get()]))
  if o.type!='MESH':continue
  for c,k,n,t in ((o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')):
   ar=array.array(t,[0])*(len(c)*n);c.foreach_get(k,ar);h.update(ar)
  for m in o.material_slots:h.update(((m.material.name if m.material else '')+'\0').encode())
 return h.hexdigest()
def bvh(objs,bounds):
 def out(B):return any(max(p[i] for p in B)<a or min(p[i] for p in B)>b for i,(a,b) in enumerate(bounds))
 v=[];f=[];n=[]
 dg=bpy.context.evaluated_depsgraph_get()
 for ob in objs:
  if ob.type!='MESH' or ob.hide_render:continue
  M=ob.matrix_world
  if out([M@Vector(p) for p in ob.bound_box]):continue
  # Respect legacy masks: raw meshes can contain whole redundant wall copies.
  mesh=ob.evaluated_get(dg).data if ob.modifiers else ob.data
  u=[M@p.co for p in mesh.vertices];k=len(v);v.extend(u)
  for poly in mesh.polygons:
   if not out([u[i] for i in poly.vertices]):
    f.append(tuple(k+i for i in poly.vertices));n.append(ob.name)
 T=BVHTree.FromPolygons(v,f)
 def hit(p,d,s):
  q,_,i,_=T.ray_cast(Vector(p),Vector(d),s)
  return (tuple(round(v,6) for v in q),n[i]) if q else None
 return hit
from math import sin,cos,pi
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-193,-172),(150.4,157.2),(31,56))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
oldfields=bvh([o for o in old if o.name.startswith(('S426 |','S472 |','S246 |'))],R)
def ground(x,y):
 h=G((x,y,55),(0,0,-1),24)
 assert h,(x,y);return h[0][2]
def mix(a,b,t):return (1-t)*a+b*t
def linear(Q,t):
 for (a,v),(b,w) in zip(Q,Q[1:]):
  if t<=b:return mix(v,w,(t-a)/(b-a))
 return Q[-1][1]
lobes=[
 (-191.40,-187.85,152.52,.88,.98,[(0,0),(.16,.85),(.42,1.15),(.67,.88),(.88,1.02),(1,0)]),
 (-186.72,-181.63,153.38,1.54,1.31,[(0,0),(.15,.89),(.42,1.38),(.55,1.33),(.69,.98),(.82,1.22),(1,0)]),
 (-181.01,-174.03,154.49,1.63,1.23,[(0,0),(.18,1.12),(.36,1.32),(.48,1.02),(.58,1.42),(.84,.94),(1,0)])
]
N=120;M=36
def point(j,t,v):
 a,b,c,w,H,key=lobes[j];x=mix(a,b,t)
 taper=sin(pi*t)**.64;center=c+(.17+.05*j)*sin(2*pi*t-.65)+.27*(t-.5)
 center+=.13*sin(6*pi*t+.7*j)*taper
 width=.27+w*taper*(1+.14*cos(t*9-1.1*j));y=center+v*width*(1 if v>=0 else .86)
 p=linear([(-1,0),(-.81,.09),(-.63,.26),(-.48,.52),(-.30,.81),(-.09,1),(.13,.91),(.28,.77),(.38,.455),(.51,.425),(.64,.19),(.76,.151),(.84,.074),(1,0)],v)
 cut=sum(depth*math.exp(-((t-t0-.055*v)/q)**2) for t0,q,depth in ((.31,.027,.27),(.66,.018,.32),(.85,.023,.19)))
 dz=H*linear(key,t)*p*(1-min(.52,cut))+.078*taper*(1-v*v)*(sin(t*77+v*8+j)+.34*cos(t*93-v*19))-.076
 return x,y,ground(x,y),dz
def build():
 C=bpy.data.collections.new(P+'North headland | stepped slip scars and turf feathers');S.collection.children.link(C)
 mats=[]
 for name,rgb in [('Buried iron-gray talus',(.283,.293,.255)),('Tight bed lamination',(.283,.311,.304)),('Weathered pale cleave',(.369,.378,.338)),('Grey-green lichen',(.389,.424,.315)),('Salt-fed olive turf',(.355,.403,.262)),('Fresh blue-gray cut',(.262,.304,.306)),('Sandy leached seam',(.398,.395,.315))]:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*rgb,1);m.use_nodes=True
  f=m.node_tree;s=f.nodes.get('Principled BSDF');s.inputs['Roughness'].default_value=.93
  T=f.nodes.new('ShaderNodeTexCoord');no=f.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=9.8;no.inputs['Detail'].default_value=4.3
  ramp=f.nodes.new('ShaderNodeValToRGB')
  for e,k,y in zip(ramp.color_ramp.elements,(.74,1.26),(.16,.86)):e.position=y;e.color=(*(a*k for a in rgb),1)
  bump=f.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.043;bump.inputs['Strength'].default_value=.23
  f.links.new(T.outputs['Object'],no.inputs['Vector']);f.links.new(no.outputs['Fac'],ramp.inputs['Fac']);f.links.new(no.outputs['Fac'],bump.inputs['Height']);f.links.new(bump.outputs[0],s.inputs['Normal']);f.links.new(ramp.outputs[0],s.inputs['Base Color']);mats.append(m)
 for j,label in enumerate(('Western split lip','Central flaked knee','Eastern heather backed fold')):
  n=P+label;vertices=[];faces=[];mi=[]
  for i in range(N+1):
   for k in range(M+1):
    x,y,z,h=point(j,i/N,2*k/M-1);vertices.append((x,y,z+h))
  D=len(vertices);vertices.extend((x,y,ground(x,y)-.32-.11*sin(pi*(i//(M+1))/N)) for i,(x,y,z) in enumerate(vertices.copy()))
  for i in range(N):
   t=(i+.5)/N
   for k in range(M):
    v=2*(k+.5)/M-1;a=i*(M+1)+k;quad=(a,a+M+1,a+M+2,a+1)
    faces.extend([quad,tuple(D+t for t in quad[::-1])])
    u=v+.023*sin(t*25+j)+.032*cos(t*44-v*2)
    mat=4 if u<-.63 else 3 if u<-.34 else 2 if u<-.005 else 5 if u<.29 else 6 if u<.403 else 1 if u<.50 else 2 if u<.63 else 5 if u<.73 else 0
    F=.23*sin(i*1.718+k*.133)+.35*cos(i*.331-k*.482)+.38*cos(i*.163+k*.723)
    if F>.58:mat=3 if u<.48 else 6
    if .31<u<.81 and F<-.78:mat=1
    mi.extend((mat,0))
  for i in range(N):
   for k in (0,M):
    a=i*(M+1)+k;faces.append((a,a+D,a+D+M+1,a+M+1));mi.append(0)
  for i in (0,N):
   for k in range(M):
    a=i*(M+1)+k;faces.append((a,a+1,a+1+D,a+D));mi.append(0)
  mesh=bpy.data.meshes.new(n);mesh.from_pydata(vertices,[],faces)
  for m in mats:mesh.materials.append(m)
  for p,index in zip(mesh.polygons,mi):p.material_index=index
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
  ob=bpy.data.objects.new(n,mesh);C.objects.link(ob)
def qa():
 ob=[bpy.data.objects[P+n] for n in ('Western split lip','Central flaked knee','Eastern heather backed fold')];assert len([x for x in S.objects if x.name.startswith(P)])==3
 T=bvh(ob,R);bearing=feather=clear=0;peaks=[]
 for j,o in enumerate(ob):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>.25,o.name;bm.free()
  H=bvh([o],R);peak=0
  for i in range(1,101):
   t=i/101
   for v in (-.97,-.72,-.42,-.10,.12,.41,.69,.97):
    x,y,z,h=point(j,t,v);a=H((x,y,z+2.8),(0,0,-1),3.2);b=H((x,y,z-.65),(0,0,1),.56)
    assert a and b and abs(a[0][2]-z-h)<.12 and b[0][2]<z-.19,(o.name,t,v,a,b)
    assert not oldfields((x,y,55),(0,0,-1),55-z+.15),(x,y)
    if abs(v)>.95:assert a[0][2]<z+.09;feather+=1
    peak=max(peak,a[0][2]-z);bearing+=1
  assert peak>.68;peaks.append(round(peak,3))
 for x in (-192.2,-191.58,-187.75,-187.32,-186.85,-181.58,-181.37,-181.13,-173.9,-173.4):
  for j in range(32):
   y=150.64+j*.204
   assert not T((x,y,55),(0,0,-1),24),(x,y);clear+=1
 return dict(stage='S480',closed_slope_shoulders=len(ob),ridge_span_m=17.37,max_surface_rises_m=peaks,terrain_bearings=bearing,buried_edge_probes=feather,open_cut_and_flank_probes=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S480 Three segmented north headland slip scars']='Three asymmetric bands of cleaved shale rooted in original V002 ground; preserved north slumps, alder bases and channels between the shoulders. Static bed shapes, no erosion simulated.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
