"""S496 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S496 | '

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
from math import sin,cos,pi,tau,exp,sqrt
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-276.7,-259),(-37,-17),(1,24))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
def ground(x,y):
 q=G((x,y,23.9),(0,0,-1),24)
 assert q,(x,y);return q[0][2]
B0=Vector((1,0,0))
def path(t):
 u=sin(pi*t)
 x=-267.45+1.16*t-.66*u+.29*sin(2*pi*t)*u
 y=-32.6+11.08*t+.51*max(0,u)*sin(3.2*pi*t)
 n=ground(-267.45,-32.6);s=ground(-266.29,-21.52)
 z=n+(s-n)*t-1.75+6.91*u**.74+.75*sin(2.25*pi*t)*u-.23*exp(-((t-.72)/.07)**2)
 return Vector((x,y,z))
def cross(n,i,N=129,K=48):
 t=n/(N-1)
 P=path(t);v=(path(min(t+.002,1))-path(max(t-.002,0))).normalized()
 b=(B0-v*B0.dot(v)).normalized();d=b.cross(v).normalized()
 f=tau*i/K;u=sin(pi*t)
 lob=1+.12*sin(5*f+.42)+.115*cos(3*f+3.6*t)+.042*sin(9*f-2.6*t)+.023*sin(17*f+11*t)
 slit=.16*exp(-((t-.36+.014*sin(f-1))/.013)**2)+.13*exp(-((t-.64+.014*cos(2*f))/.019)**2)
 q=(lob-slit)
 rx=1.47-.38*u+.44*exp(-((t-.133)/.205)**2)+.28*sin(2.24*pi*t+.1)*u
 ry=1.53-.20*u+.46*exp(-((t-.118)/.17)**2)+.19*sin(4.19*pi*t+.3)*u
 p=P+q*(b*cos(f)*rx+d*sin(f)*ry)
 p.x+=.050*cos(14*f+t*91)+.072*sin(40*t+4*f)
 p.z+=.071*sin(48*t+6*f)+.034*cos(67*t-11*f)
 return p
def mesh(n,V,F,M,C,j):
 me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F)
 for m in M:me.materials.append(m)
 for p,k in zip(me.polygons,j):p.material_index=k
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new(P+n,me);C.objects.link(o)
def build():
 C=bpy.data.collections.new(P+'Western stone gate on the tidal bench');S.collection.children.link(C);M=[]
 for i,(n,rgb,rough) in enumerate([
  ('Tideworn charcoal greywacke',(.245,.263,.247),.91),('Green-grey stratified slate',(.285,.311,.276),.90),('Light riven bedding',(.332,.351,.306),.89),
  ('Dark eroded joint',(.221,.246,.224),.93),('Ochre iron staining',(.338,.298,.235),.91),('Quartz line fragments',(.432,.407,.341),.85),
  ('Salt scabs and old mica',(.337,.360,.340),.91),('Windward olive lichen',(.344,.370,.262),.95),('Rear dry bedrock',(.288,.303,.258),.92)]):
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
  T=m.node_tree;S0=T.nodes.get('Principled BSDF');S0.inputs['Roughness'].default_value=rough
  co=T.nodes.new('ShaderNodeTexCoord');n=T.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=6.35;n.inputs['Detail'].default_value=5.1
  ramp=T.nodes.new('ShaderNodeValToRGB')
  for e,k in zip(ramp.color_ramp.elements,(.66,1.21)):e.position=(.12 if k<1 else .88);e.color=(*(v*k for v in rgb),1)
  b=T.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=.076
  T.links.new(co.outputs['Object'],n.inputs['Vector']);T.links.new(n.outputs['Fac'],ramp.inputs[0]);T.links.new(n.outputs['Fac'],b.inputs['Height']);T.links.new(ramp.outputs[0],S0.inputs['Base Color']);T.links.new(b.outputs[0],S0.inputs['Normal']);M.append(m)
 N=129;K=48;V=[cross(n,i,N,K) for n in range(N) for i in range(K)];F=[tuple(reversed(range(K)))];m=[0]
 for n in range(N-1):
  for i in range(K):
   a=n*K;k=(i+1)%K;f=(a+i,a+k,a+k+K,a+i+K);F.append(f)
   q=cos(tau*(i+.5)/K);P1=sum((V[j] for j in f),Vector())*.25
   x,y,z=P1
   lay=(z*.82+(y+27)*.245+(x+268)*.648+.077*cos(1.6*y+.58*z)+.035*cos(3.85*y-2.4*z))%.88
   p=cos(.62*y+z*.88)*sin(.73*y-x*1.02)+.40*sin(x*.95+z*1.2)
   if lay<.084:k=3
   elif lay<.141:k=5 if p>.65 else 2
   elif lay<.40:k=2 if p>.20 else 1
   elif lay<.47:k=4 if p>.11 else 0
   elif lay<.65:k=0 if q<.2 else 8
   else:k=(7 if p>.73 else 6 if p<-.78 else 1)
   m.append(k)
 F.append(tuple((N-1)*K+i for i in range(K)));m.append(8)
 mesh('Continuous bedded arch, split crown and two roots',V,F,M,C,m)
 for j,(X,Y,w,l,a,hh) in enumerate([(-268.95,-32.4,1.43,2.32,-.31,1.37),(-265.1,-22.0,1.62,2.95,.59,1.63),(-269.75,-30.84,.84,1.04,.24,.74),(-268.82,-21.05,1.03,1.41,.59,1.04)]):
  U=Vector((cos(a),sin(a),0));W=Vector((-sin(a),cos(a),0));V=[];F=[];K=[];J=34;L=17
  for s in (1.,.95,.68,.37,.13):
   for k in range(J):
    f=tau*k/J;p=Vector((X,Y,0))+(U*(w*cos(f))+W*(l*sin(f)))*s*(1+.13*cos(3*f+j)+.083*sin(5*f+j)+.039*cos(7*f))
    g=ground(p.x,p.y)
    p.z=g+(-.48 if s==1. else (1-s)**.58*hh*(.9+.14*cos(f+j)+.07*sin(8*f))-.005)
    V.append(p)
  F=[tuple(reversed(range(J)))];K=[0]
  for i in range(4):
   for k in range(J):
    a=i*J;b=(k+1)%J;F.append((a+k,a+b,a+b+J,a+k+J))
    K.append([0,1,2,8][((k+3*j)//10+i//2)%4])
  F.append(tuple(4*J+i for i in range(J)));K.append(1)
  mesh(f'Riven ground root skirt {j+1}',V,F,M,C,K)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==5
 H=bvh(obs,R);bear=clear=lintel=0
 for ob in obs:
  bm=bmesh.new();bm.from_mesh(ob.data);assert bm.calc_volume(signed=True)>1.1 and all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name;bm.free()
  V=ob.data.vertices
  ends=48 if 'Continuous' in ob.name else 34
  for v in list(V)[:ends]+(list(V)[-ends:] if 'Continuous' in ob.name else []):
   x,y,z=v.co;g=ground(x,y);assert z<g-.21,(ob.name,x,y,z,g);bear+=1
 for j in range(23):
  y=-28.17+.124*j
  for x in (-268.32,-267.82,-267.28,-267.02,-266.61):
   g=ground(x,y)
   h=H((x,y,g+.11),(0,0,1),1.67)
   assert not h,(x,y,g,h)
   clear+=1
  q=H((-267.72,y,18.8),(0,0,-1),11)
  if q and q[0][2]>ground(-267.72,y)+2.12:lintel+=1
 assert lintel>=19,lintel
 for i in range(31):
  y=-36.2+.61*i
  for x in (-274.4,-273.9,-273.4,-272.95):
   assert not H((x,y,22),(0,0,-1),22),(x,y);clear+=1
 return dict(stage='S496',closed_rooted_rock_bodies=len(obs),old_rock_contact_probes=bear,arch_opening_and_water_probes=clear,crown_probe_cross_sections=lintel,center_rise_m=round(path(.51).z-ground(path(.51).x,path(.51).y),3),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S496 West coastal bedded rock gate']='Continuous naturally eroded bedding shelf with real open arch and two embedded roots, on the west headland bench. Existing terrain, routes and water preserved.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
