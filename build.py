"""S472 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S472 | '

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
old=[o for o in S.objects if not o.name.startswith(P)]
R=((-216,-190),(149.8,155.8),(35,49))
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
C=None;M=[]
def ground(x,y):
 h=G((x,y,49),(0,0,-1),14)
 assert h,(x,y)
 return h[0][2]
def mat(n,c):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
 f=m.node_tree;shader=f.nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.96
 tex=f.nodes.new('ShaderNodeTexCoord');noi=f.nodes.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=13.6;noi.inputs['Detail'].default_value=4.0
 ramp=f.nodes.new('ShaderNodeValToRGB')
 for e,k,p in zip(ramp.color_ramp.elements,(.70,1.23),(.13,.90)):e.position=p;e.color=(*(x*k for x in c),1)
 f.links.new(tex.outputs['Object'],noi.inputs['Vector']);f.links.new(noi.outputs['Fac'],ramp.inputs['Fac']);f.links.new(ramp.outputs[0],shader.inputs['Base Color'])
 bump=f.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.071
 f.links.new(noi.outputs['Fac'],bump.inputs['Height']);f.links.new(bump.outputs[0],shader.inputs['Normal'])
 return m
A=90;B=24
axes=((-214.52,-205.27,153.02,1.14),(-204.60,-192.64,152.50,1.30))
def values(Q,t):
 for i in range(len(Q)-1):
  a,v=Q[i];b,w=Q[i+1]
  if t<=b:
   u=(t-a)/(b-a)
   return (1-u)*v+u*w
 return Q[-1][1]
def shape(j,t,v):
 a,b,y,w=axes[j]
 phase=1.1*j;tide=sin(pi*t)**.63
 x=a+(b-a)*t
 drift=(((0,.06),(.16,.10),(.44,-.15),(.53,.21),(.76,.29),(1,-.07)),((0,.39),(.17,.27),(.38,-.05),(.57,-.12),(.75,.28),(.93,.05),(1,.10)))[j]
 cut=(((0,.57),(.17,.74),(.29,.61),(.49,1.03),(.58,.82),(.73,.99),(.83,.62),(1,.61)),((0,.62),(.19,.86),(.34,.69),(.48,1.04),(.65,.83),(.79,.93),(.94,.59),(1,.57)))[j]
 c=y+values(drift,t)+.047*cos(24*t+phase)
 Sth=min(c-(151.50 if not j else 150.75),.44+w*tide*(.54+.18*sin(t*6.8+phase)))
 Nth=min(154.43-c,.35+w*tide*values(cut,t))
 y=c+(Sth if v<0 else Nth)*v
 z=ground(x,y)
 # Angular weathering terraces, asymmetric toward the sea.
 bands=((-1,-.024),(-.70,.050),(-.35,.234),(-.07,.588),(.14,1.00),(.30,.955),(.43,.756),(.52,.731),(.66,.42),(.77,.429),(.92,.133),(1,-.03))
 k=next((i for i in range(len(bands)-1) if bands[i][0]<=v<=bands[i+1][0]),len(bands)-2)
 q,h=bands[k];p,H=bands[k+1];u=(v-q)/(p-q)
 keys=(((0,.86),(.19,1.08),(.37,.92),(.52,1.24),(.72,1.19),(.88,.85),(1,.67)),((0,.58),(.12,.91),(.30,1.15),(.46,1.09),(.58,.74),(.79,1.26),(.91,.88),(1,.70)))[j]
 amp=values(keys,t)*tide
 seam=(.13+.11*cos(24*t+phase)**2) if (abs(t-(.39 if j else .53))<.025) else 0
 dz=((1-u)*h+u*H)*(amp-seam)+.043*sin(t*78+v*8.0)*tide*(1-v*v)-.024
 return x,y,z,dz
def ledge(j):
 V=[];F=[];K=[];d=(A+1)*(B+1)
 for layer in (0,1):
  for i in range(A+1):
   t=i/A
   for k in range(B+1):
    v=2*k/B-1;x,y,z,h=shape(j,t,v)
    V.append((x,y,z+(h if layer==0 else -.34-.12*sin(pi*t))))
 for i in range(A):
  for k in range(B):
   v=2*(k+.5)/B-1;a=i*(B+1)+k
   q=(a,a+B+1,a+B+2,a+1);F.extend([q,tuple(d+h for h in q[::-1])])
   n=.10*sin(i*1.307+k*.61)+.083*cos(i*.526-k*.82)
   mat=(4 if v<-.72 else 3 if v<-.30 else 2 if v<.38 else 1 if v<.55 else 3 if v<.68 else 2 if v<.81 else 0)
   if mat in (2,3,4) and n>.13:mat=5
   if .52<v<.81 and n<-.126:mat=1
   K.extend([mat,0])
 for i in range(A):
  for k in (0,B):
   a=i*(B+1)+k;F.append((a,a+d,a+d+B+1,a+B+1));K.append(0)
 for i in (0,A):
  for k in range(B):
   a=i*(B+1)+k;F.append((a,a+1,a+1+d,a+d));K.append(0)
 m=bpy.data.meshes.new(P+'weathered crest '+str(j+1));m.from_pydata(V,[],F)
 for a in M:m.materials.append(a)
 for p,n in zip(m.polygons,K):p.material_index=n
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=bpy.data.objects.new(P+('West' if not j else 'East')+' continuous jointed shale crown',m);C.objects.link(o)
def build():
 global C,M
 C=bpy.data.collections.new(P+'North ridge | twin broken shale crests');S.collection.children.link(C)
 M=[mat('Iron-gray shale toe',(.266,.270,.248)),mat('Cold open joint',(.220,.245,.246)),
    mat('Cleaved slate bedding',(.283,.310,.303)),mat('Pale wind-worn crown',(.341,.351,.316)),
    mat('Fine weathered turf edge',(.321,.352,.242)),mat('Lichen-grey old surface',(.373,.381,.303))]
 ledge(0);ledge(1)
def qa():
 o=sorted([o for o in S.objects if o.name.startswith(P)],key=lambda k:k.name,reverse=True);assert len(o)==2
 T=bvh(o,R);bear=seat=gap=0
 for j,p in enumerate(o):
  b=bmesh.new();b.from_mesh(p.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1,b.calc_volume(signed=True);b.free()
  for q in p.data.vertices:
   x,y,z=q.co;assert -214.54<x<-192.62 and 150.73<y<154.46 and 37<z<47.45,(p.name,tuple(q.co))
  t0=bvh([p],R)
  for i in range(101):
   t=(i+.52)/102
   for v in (-.78,-.50,-.25,.0,.25,.5,.75):
    x,y,z,h=shape(j,t,v);top=t0((x,y,z+1.7),(0,0,-1),2);root=t0((x,y,z-.60),(0,0,1),.59)
    assert top and root and abs((top[0][2]-z)-h)<.16 and root[0][2]<z-.28,(j,t,v,top,root)
    bear+=1
   for v in (-.998,.998):
    x,y,z,_=shape(j,t,v);q=t0((x,y,z+1.7),(0,0,-1),2)
    if q:assert q[0][2]<z+.04;seat+=1
 for i in range(113):
  x=-214.8+i*.20
  for y in (150.59,150.70,154.5,154.67,155.04):
   assert not T((x,y,49),(0,0,-1),14);gap+=1
 for i in range(28):
  y=150.70+i*.139
  for x in (-205.22,-205.04,-204.93,-204.75,-204.65):
   assert not T((x,y,49),(0,0,-1),14);gap+=1
 assert seat>145,seat
 return dict(stage='S472',rooted_shale_crests=2,stone_span_m=21.88,actual_terrain_seatings=bear,buried_outer_feathers=seat,untouched_crests_and_gaps=gap,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S472 Twin shale crest']='Two layered old shale crests emerge above S401 and beside the north woods on actual V002 ground. The existing turf-slump and open crest gap are retained.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
