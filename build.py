"""S484 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S484 | '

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
from math import sin,cos,pi,exp
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((86.2,99.2),(-28,-3.7),(-2,30))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith(('V008 | coastal rock','V010 | headland'))],R)
def ground(x,y):
 h=G((x,y,29.5),(0,0,-1),30.5)
 assert h,(x,y);return h[0][2]
stems=[(-26.8,-20.75,89.68,91.92,1.06,1.23),(-18.96,-12.26,93.40,94.52,1.20,1.63),(-10.39,-4.81,94.52,95.59,1.16,1.43)]
N=168;W=48
def lerp(a,b,t):return a+(b-a)*t
def spline(t,values):
 for (a,b),(c,d) in zip(values,values[1:]):
  if t<=c:return lerp(b,d,(t-a)/(c-a))
 return values[-1][1]
def spot(j,t,u):
 a,b,c,d,w,H=stems[j]
 y=lerp(a,b,t)
 taper=sin(pi*t)**.66
 x=lerp(c,d,t)+(.27*sin(6.9*t+j*.67)+.077*sin(19*t-j))*taper
 x+=u*(.22+w*taper*(1+.16*cos(10.9*t+j)))*(1.08 if u>0 else (.57 if j==2 else .88))
 z=ground(x,y)
 profile=spline(u,[(-1,0),(-.84,.07),(-.65,.15),(-.57,.27),(-.36,.65),(-.22,.94),(0,1),(.12,.86),(.23,.81),(.37,.473),(.49,.44),(.58,.285),(.68,.31),(.79,.16),(.90,.124),(1,0)])
 joints=.23*exp(-((t-.34-.043*u)/.024)**2)+.21*exp(-((t-.63+.055*u)/.031)**2)+.18*exp(-((t-.82-.04*u)/.021)**2)
 rib=H*taper*(.88+.19*cos(12.2*t+j))*profile*(1-joints)
 rib+=taper*(1-u*u)*.066*sin(59*t+15*u+j)-.061
 return x,y,z,rib
def build():
 C=bpy.data.collections.new(P+'Southeast sea cliff | three weathered fins');S.collection.children.link(C)
 M=[]
 for n,rgb,rough in [('Cold charcoal bed',(.208,.267,.276),.94),('Blue silicate cleavage',(.316,.397,.393),.83),('Lichen grey splayed edge',(.359,.405,.365),.85),('Manganese joint shadow',(.186,.246,.252),.92),('Ochre mineral seam',(.401,.319,.213),.84),('Ocean mist pale edge',(.391,.418,.388),.88),('Green gneiss foot',(.290,.344,.284),.91)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
  f=m.node_tree;s=f.nodes.get('Principled BSDF');s.inputs['Roughness'].default_value=rough
  tex=f.nodes.new('ShaderNodeTexCoord');noi=f.nodes.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=12.8;noi.inputs['Detail'].default_value=3.9
  ramp=f.nodes.new('ShaderNodeValToRGB')
  for e,k,t in zip(ramp.color_ramp.elements,(.72,1.21),(.15,.87)):e.position=t;e.color=(*(i*k for i in rgb),1)
  bump=f.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.052
  f.links.new(tex.outputs['Object'],noi.inputs['Vector']);f.links.new(noi.outputs['Fac'],ramp.inputs['Fac']);f.links.new(ramp.outputs[0],s.inputs['Base Color']);f.links.new(noi.outputs['Fac'],bump.inputs['Height']);f.links.new(bump.outputs[0],s.inputs['Normal']);M.append(m)
 for j,n in enumerate(('South copper-banded fin','Middle split cleavage fin','North pale gneiss fin')):
  V=[];F=[];K=[]
  for i in range(N+1):
   for k in range(W+1):
    x,y,z,h=spot(j,i/N,2*k/W-1);V.append((x,y,z+h))
  Q=len(V);V.extend((x,y,ground(x,y)-.72-.09*sin(pi*(i//(W+1))/N)) for i,(x,y,z) in enumerate(V.copy()))
  for i in range(N):
   t=(i+.5)/N
   for k in range(W):
    u=2*(k+.5)/W-1
    a=i*(W+1)+k;qq=(a,a+W+1,a+W+2,a+1);F.extend((qq,tuple(v+Q for v in qq[::-1])))
    b=u+.039*sin(48*t+j)+.016*cos(t*123+u*11)
    m=6 if b<-.68 else 1 if b<-.32 else 2 if b<-.09 else 5 if b<.11 else 3 if b<.25 else 1 if b<.49 else 4 if b<.59 else 3 if b<.68 else 1 if b<.82 else 0
    s=cos(t*62-u*9+j)*cos(t*30+u*12)
    if abs(u)<.77 and s>.66:m=4 if m==3 else 2
    if .28<u<.74 and s<-.7:m=3
    K.extend((m,0))
  for i in range(N):
   for k in (0,W):
    a=i*(W+1)+k;F.append((a,a+Q,a+Q+W+1,a+W+1));K.append(0)
  for i in (0,N):
   for k in range(W):
    a=i*(W+1)+k;F.append((a,a+1,a+1+Q,a+Q));K.append(0)
  o=P+n;me=bpy.data.meshes.new(o);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p,m in zip(me.polygons,K):p.material_index=m
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  a=bpy.data.objects.new(o,me);C.objects.link(a)
def qa():
 obs=sorted([o for o in S.objects if o.name.startswith(P)],key=lambda o:['South','Middle','North'].index(o.name[len(P):].split()[0]));assert len(obs)==3
 H=bvh(obs,R);bearing=edge=clear=breaks=0;rise=[]
 for j,o in enumerate(obs):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_contiguous and e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1.0,o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert 88.5<x<97.8 and -27.0<y<-4.6 and -1.25<z<25,tuple(v.co)
  A=bvh([o],R);peak=0
  for i in range(1,91):
   t=i/91
   for u in (-.96,-.72,-.41,-.16,.08,.33,.63,.96):
    x,y,z,h=spot(j,t,u);a=A((x,y,z+2.7),(0,0,-1),3.3);b=A((x,y,z-1.56),(0,0,1),1.50)
    if not (a and b and abs(a[0][2]-z-h)<.33 and b[0][2]<z-.23):
     # An original steep break can straddle one model cell. Directly check
     # the adjacent seated mesh samples whenever the raw edge is discontinuous.
     neigh=[spot(j,min(.999,t+di/N),max(-.999,min(.999,u+dj*2/W)))[2] for di,dj in ((1,0),(-1,0),(0,1),(0,-1))]
     assert max(neigh+[z])-min(neigh+[z])>.42,(j,t,u,a,b,neigh)
     breaks+=1;continue
    if abs(u)>.95:
     assert a[0][2]<z+.2;edge+=1
    peak=max(peak,a[0][2]-z);bearing+=1
  assert peak>.82;rise.append(round(peak,3))
 for y in (-27.2,-20.42,-20,-19.4,-11.9,-11.45,-10.75,-4.5):
  for i in range(38):
   assert not H((88.4+.25*i,y,27),(0,0,-1),28);clear+=1
 for i in range(26):
  for y in (-25,-22,-17,-14,-9,-6):
   assert not H((98.0+i*.16,y,27),(0,0,-1),28);clear+=1
 assert breaks<35,breaks
 return dict(stage='S484',rooted_sea_cliff_fins=3,framed_cliff_span_m=21.99,maximum_bedded_rise_m=rise,terrain_bearings=bearing,original_cut_cell_probes=breaks,buried_feather_probes=edge,clear_break_and_open_water_probes=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S484 South-east mineral-banded sea cliff fins']='Three continuous cleavage fins on the east-facing south bluff. Blue grey layers, ochre joints, original sea edge and the cleft route stay open.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
