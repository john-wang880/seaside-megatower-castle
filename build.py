"""S500 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S500 | '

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
from math import sin,cos,tau,pi,atan2,sqrt
from mathutils.noise import noise_vector
R=((-189,-147),(-190,-141),(-6,23));A=Vector
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
old=[o for o in S.objects if not o.name.startswith(P)]
ground=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
def z(x,y):
 g=ground((x,y,23),(0,0,-1),29);assert g,(x,y)
 return g[0][2]
# Two separate rock tongues with a narrow untouched natural wash, not a new path.
C1=[(-177.3,-151.4),(-174.3,-153.1),(-170.4,-154.3),(-167.1,-157.4),(-164.3,-161.2),(-161.9,-164.7),(-161.55,-170.8)]
C2=[(-181.6,-157.7),(-180.35,-160.95),(-178.72,-164.15),(-174.5,-167.25),(-171.0,-171.5),(-169.1,-175.05),(-166.6,-177.4)]
def cat(C,t):
 q=(len(C)-1)*t;i=min(int(q),len(C)-2);s=q-i
 a,b,c,d=[A(C[j]) for j in (max(0,i-1),i,i+1,min(i+2,len(C)-1))]
 return (b*2+(-a+c)*s+(a*2-b*5+c*4-d)*s*s+(-a+b*3-c*3+d)*s*s*s)*.5
def mold(C,t,u,gain,W):
 p=cat(C,t);d=cat(C,min(1,t+.003))-cat(C,max(0,t-.003));d.normalize()
 n=A((-d.y,d.x));e=sin(pi*t)
 a=(.24+.76*e**.64)*(1+.11*sin(tau*t*2.1)+.062*sin(tau*t*7))
 y=u*W*a+.17*e*sin(tau*t*3)
 p+=y*n;g=z(*p)
 # Fast sea edge, sheltered landward shoulder. A few dipping layers crest and taper into ground.
 k=(max(0,1-abs(u-.048)/1.048))**(.54 if u<.04 else 1.07)
 fault=(.35+.65*(.5+.5*cos(tau*(t*2.52+u*.08)))**.25)
 slot=1 if C is C1 else (1-.999*math.exp(-((t-.49)/.044)**4))
 envelope=e**.62*k*slot
 H=-.19+gain*envelope*(.77+.23*fault)+.21*(sin(tau*(1.4*t+1.15*u))+.29*sin(tau*(9.1*t+2*u)))*envelope
 return (p.x,p.y,g+H,g)
def build():
 c=bpy.data.collections.new(P+'Southwest headland | twin quartz-slate shelves');S.collection.children.link(c)
 mats=[]
 for n,rgb,rough,d in [
  ('Wet midnight slate',(.115,.155,.167),.53,.024),('Blue-grey slate',(.213,.259,.279),.73,.036),
  ('Glaucous slate bedding',(.257,.315,.331),.66,.025),('Iron-sand seam',(.315,.254,.182),.59,.023),
  ('Sea-worn quartz pale',(.451,.472,.417),.54,.014),('Copper moss',(.242,.274,.142),.94,.019),
  ('Dark fissure edge',(.116,.144,.155),.85,.016),('Shell and beach grit',(.356,.318,.253),.83,.036),
  ('Pale dry seedheads',(.496,.472,.248),.89,.010),('Sea grass olive',(.207,.291,.149),.83,.012)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
  k=m.node_tree;bs=k.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
  n1=k.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=6.7;n1.inputs['Detail'].default_value=4.3
  n2=k.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=25;n2.inputs['Detail'].default_value=3.1
  ramp=k.nodes.new('ShaderNodeValToRGB')
  for e,q in zip(ramp.color_ramp.elements,(.62,1.20)):e.color=(*(q*v for v in rgb),1)
  bump=k.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.45;bump.inputs['Distance'].default_value=d
  k.links.new(n1.outputs['Fac'],ramp.inputs[0]);k.links.new(ramp.outputs[0],bs.inputs['Base Color']);k.links.new(n2.outputs['Fac'],bump.inputs['Height']);k.links.new(bump.outputs[0],bs.inputs['Normal']);mats.append(m)
 def geo(n,V,F,K):
  m=bpy.data.meshes.new(P+n);m.from_pydata(V,[],F)
  for ma in mats:m.materials.append(ma)
  for f,k in zip(m.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(P+n,m);c.objects.link(o)
 def topgeo(n,top,bot,nx,ny,icol,end):
  V=list(top)+list(bot);p=len(top);F=[];K=[]
  for i in range(nx-1):
   for j in range(ny-1):
    a=i*ny+j;b=a+ny
    F.append((a,a+1,b+1,b));K.append(icol(i,j))
    F.append((p+a,p+b,p+b+1,p+a+1));K.append(6)
  edge=list(range(ny))+[i*ny+ny-1 for i in range(1,nx)]+[(nx-1)*ny+j for j in range(ny-2,-1,-1)]+[i*ny for i in range(nx-2,0,-1)]
  for a,b in zip(edge,edge[1:]+edge[:1]):F.append((b,a,p+a,p+b));K.append(end)
  geo(n,V,F,K)
 for k,(C,amp,w) in enumerate(((C1,2.49,2.66),(C2,1.94,1.95))):
  N=101;U=27;top=[];bot=[]
  for i in range(N):
   t=i/(N-1)
   for j in range(U):
    u=-1+2*j/(U-1)
    x,y,Z,h=mold(C,t,u,amp,w)
    top.append((x,y,Z));bot.append((x,y,min(Z-.27,h-.49)))
  def col(i,j):
   t=(i+.5)/(N-1);u=-1+2*(j+.5)/(U-1)
   fa=sin(tau*(.92*t+.93*u))+.34*cos(tau*(4.4*t+.38*u))
   shade=0 if u<-.49 else 1 if u<.22 else 2
   if u<.08 and abs(fa-.30)<.15:shade=3
   if u>.35 and sin(tau*(2.2*t+.15*u))+.47*sin(tau*7.4*t)>.5:shade=5
   if u<-.12 and abs(sin(tau*(.7*t+.52*u)))<.084:shade=6
   return shade
  topgeo(('Landward' if not k else 'Outer')+' layered slate tongue',top,bot,N,U,col,0)
  spec=[(.133,.246,-.46,.044,4),(.347,.539,-.36,.053,4),(.667,.782,-.27,.044,4),(.191,.521,.58,.134,5),(.536,.786,.53,.165,5)]
  for j,(ta,tb,u,w0,ma) in enumerate(spec):
   n=42;m=7;F=[];B=[]
   for i in range(n):
    q=i/(n-1);t=ta+(tb-ta)*q
    jaw=(.17+.83*sin(pi*q)**.7)*w0*(1+.18*sin(tau*4.3*q))
    for r in range(m):
     ul=u+sin(tau*(t*1.4+j*.25))*.068+(-1+2*r/(m-1))*jaw
     x,y,Z,h=mold(C,t,ul,amp,w)
     dz=(.023 if ma==4 else .033)+sin(pi*q)*(.021 if ma==4 else .05)
     F.append((x,y,Z+dz));B.append((x,y,Z-.052))
   topgeo(('Quartz lens' if ma==4 else 'Moss cushion')+f' {k+1}.{j+1}',F,B,n,m,lambda i,r:ma,ma)
 # A tapered irregular apron of storm-sorted shingle between the trees and tide shelves.
 centers=[(-165.2,-151.7),(-162.8,-153.2),(-160.75,-155.0),(-159.9,-158.1)]
 T=[];B=[];N=47;U=14
 for i in range(N):
  t=i/(N-1);p=cat(centers,t);q=cat(centers,min(1,t+.008))-cat(centers,max(0,t-.008));q.normalize()
  n=A((-q.y,q.x));e=sin(pi*t)
  for j in range(U):
   u=-1+2*j/(U-1);x,y=p+n*(u*(.23+1.16*e)*(1+.12*cos(tau*3.3*t)))
   g=z(x,y);H=g-.098+(.24+.039*sin(tau*6.5*t))*e**.68*(1-u*u)**.72
   T.append((x,y,H));B.append((x,y,min(H-.14,g-.223)))
 topgeo('Weathered shell-grit storm apron',T,B,N,U,lambda i,j:7 if (i*31+j*19)%11 else 3,7)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==13,len(obs)
 H=bvh(obs,R);seats=clear=crest=0;extent=[1e10,-1e10,1e10,-1e10]
 foreign=bvh([o for o in old if o.name.startswith(('S28 |','S175 |','S193 |','S199 |','S208 |','S412 |','S414 |','S421 |','S430 |','S444 |','S488 |'))],R)
 # Actual earlier tide basin, natural walk and forest bounds remain clear; no edits to sea or older terrain.
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1.e-7 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
  for i,v in enumerate(o.data.vertices):
   x,y,zz=v.co;extent[0]=min(x,extent[0]);extent[1]=max(x,extent[1]);extent[2]=min(y,extent[2]);extent[3]=max(y,extent[3])
   assert -184<x<-158.3 and -178.7<y<-149.7 and zz>-.8,(o.name,x,y,zz)
   if 'slate tongue' in o.name and i>=len(o.data.vertices)//2 and i%11==0:
    assert zz<z(x,y)-.44,(o.name,x,y,zz,z(x,y));seats+=1
 for C,amp,w in ((C1,2.49,2.66),(C2,1.94,1.95)):
  for j in range(7,42):
   x,y,H0,g=mold(C,j/49,0,amp,w)
   p=H((x,y,23),(0,0,-1),29)
   if C is C2 and abs(j/49-.49)<.064:
    if abs(j/49-.49)<.024: assert p and p[0][2]<g-.07,(x,y,p,g)
    continue
   assert p and p[0][2]>g+.65,(x,y,p,g)
   q=foreign((x,y,23),(0,0,-1),29);assert not q or q[0][2]<g+.07,(x,y,q,g)
   crest+=1
 for a,b,c,d in ((-159.51,-146.65,-174.05,-164.0),(-166,-151,-146.0,-139.0),(-184,-158.5,-180.9,-178.7),(-164.2,-157,-181.8,-176.8)):
  for i in range(19):
   for j in range(21):
    p=(a+(b-a)*i/18,c+(d-c)*j/20,22)
    assert not H(p,(0,0,-1),28),p;clear+=1
 # Sample the empty wash between corresponding ridge centre cuts, not an artificial ditch.
 wash=0
 for i in range(10,42):
  t=i/50;p=cat(C1,t)*.47+cat(C2,t)*.53
  for d in (-.38,0,.38):
   q=(p.x+d,p.y,22)
   assert not H(q,(0,0,-1),28),q;wash+=1
 assert seats>=460
 return dict(stage='S500',continuous_slate_tongues=2,storm_shingle_apron=1,closed_batches=len(obs),terrain_seating_probes=seats,visible_crest_probes=crest,water_path_slope_clearance_probes=clear,open_wash_probes=wash,extent=[round(v,3)for v in extent],old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S500 Southwest tide shelves']='Two bank-seated folded slate shelves with a fractured outer neck, six broken quartz lenses, four moss cushions and a taper of storm shingle. The older tide bowl and approaches remain, with an open natural wash between shelves.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
