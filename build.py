"""S498 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S498 | '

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
from math import sin,cos,pi,tau,sqrt
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((109,122),(10,25),(-2.5,6.5))
old=[o for o in S.objects if not o.name.startswith(P)]
rock=[o for o in old if o.name.startswith(('V008 | coastal rock','S449 |','S363 |')) and not any(w in o.name.lower()for w in ('surface','water','pool','tide fill','foam'))]
G=bvh(rock,R)
W=bvh([o for o in old if o.name.startswith('S250 |') and any(w in o.name.lower()for w in ('water','pool'))],R)
def P3(x,y,z):return Vector((x,y,z))
def ground(x,y):
 a=G((x,y,6),(0,0,-1),9)
 assert a,(x,y)
 return a[0][2]
def curve(p,steps=9):
 a=[p[0]]+p+[p[-1]];r=[]
 for j in range(len(p)-1):
  x,y,z,w=a[j:j+4]
  for i in range(steps):
   t=i/steps
   r.append(.5*((2*y)+(-x+z)*t+(2*x-5*y+4*z-w)*t*t+(-x+3*y-3*z+w)*t*t*t))
 return r+[p[-1]]
def mats():
 M=[]
 for n,c,r in [('Shell-white contour feather',(.765,.754,.653),.79),('Warm neck and shoulder',(.704,.688,.575),.81),('Blue-grey tertial',(.488,.568,.585),.82),('Pale silver primary vane',(.645,.702,.706),.77),('Pale cream feather barb',(.826,.806,.706),.81),('Ochre mandible',(.696,.462,.182),.64),('Dusky tip and eyelid',(.232,.226,.145),.73),('Brown slate tarsus',(.323,.291,.195),.79),('Dark olive claws',(.151,.160,.115),.75),('Bronze-yellow iris',(.727,.534,.202),.55),('Gloss black pupil',(.020,.028,.026),.36),('Slate shadow plume',(.386,.439,.435),.79)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  T=m.node_tree;bs=T.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=r
  q=T.nodes.new('ShaderNodeTexCoord');n=T.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=42;n.inputs['Detail'].default_value=2.5
  ram=T.nodes.new('ShaderNodeValToRGB')
  for e,v in zip(ram.color_ramp.elements,(.86,1.12)):e.color=(*(x*v for x in c),1)
  T.links.new(q.outputs['Object'],n.inputs['Vector']);T.links.new(n.outputs['Fac'],ram.inputs[0]);T.links.new(ram.outputs[0],bs.inputs['Base Color']);M.append(m)
 return M
class Mesh:
 def __init__(self):self.V=[];self.F=[];self.K=[]
 def loft(self,n,coef,end):
  N=len(n[0]);q=len(n);o=len(self.V);self.V.extend(sum(n,[]))
  self.F.append(tuple(o+i for i in reversed(range(N))));self.K.append(end[0])
  for j in range(q-1):
   for i in range(N):
    k=(i+1)%N;f=(o+j*N+i,o+j*N+k,o+(j+1)*N+k,o+(j+1)*N+i)
    self.F.append(f);self.K.append(coef(j,i) if callable(coef) else coef)
  self.F.append(tuple(o+(q-1)*N+i for i in range(N)));self.K.append(end[1])
 def tube(self,pts,R,m,N=17,U=Vector((0,1,0)),asp=1):
  rings=[]
  for i,p in enumerate(pts):
   q=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
   f=q.cross(U).normalized();v=q.cross(f)
   a,b=R[i] if isinstance(R[i],tuple) else (R[i]*asp,R[i])
   rings.append([p+f*a*cos(tau*k/N)+v*b*sin(tau*k/N)for k in range(N)])
  self.loft(rings,m,(m,m) if isinstance(m,int) else (m(0,0),m(len(pts)-2,0)))
 def egg(self,p,a,b,c,ax,ay,az,m,N=28,J=16,power=1.0):
  rings=[]
  for s in range(J+1):
   w=-.999+.001998/J*s*1000
   R=max(.012,(1-w*w))**(.5*power)
   z=p+a*ax*w
   rings.append([z+b*(ay*R*cos(tau*k/N))+c*(az*R*sin(tau*k/N))for k in range(N)])
  self.loft(rings,m,(m,m)if isinstance(m,int) else (m(0,0),m(J-1,0)))
 def export(self,n,C,M):
  me=bpy.data.meshes.new(P+n);me.from_pydata(self.V,[],self.F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,self.K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o);return o
sites=[(113.58,17.86,1.66,1.08),(116.11,20.41,-1.05,.96)]
def base(j):
 x,y,angle,m=sites[j];Y=P3(-sin(angle),cos(angle),0);E=P3(cos(angle),sin(angle),0);Z=P3(0,0,1)
 center=P3(x,y,0)
 def p(x,y,z):return center+m*(x*E+y*Y+z*Z)
 ankle=[p(-.078,.091,0),p(.086,-.089,0)]
 ground0=max(ground(a.x,a.y)for a in ankle)
 center.z=ground0
 return p,E,Y,Z,ankle,m,ground0
def feet(j):
 p,E,Y,Z,ankle,m,z=base(j)
 A=[]
 for k,g in enumerate(ankle):
  d=[(.13,-.058),(.152,.003),(.118,.056),(-.064,.024 if k==0 else -.024)]
  for u,v in d:
   L=[]
   for i in range(9):
    f=i/8;pt=g+(E*u+Y*v)*m*f+Y*(.008*sin(pi*f)*m)
    h=ground(pt.x,pt.y)
    L.append(P3(pt.x,pt.y,h+.009+.003*sin(pi*f)))
   A.append(L)
 return A
def build():
 C=bpy.data.collections.new(P+'Two coastal herons on the east rock bench');S.collection.children.link(C);M=mats()
 for j in range(2):
  p,E,Y,Z,ankle,m,z=base(j);N=('Watchful high heron','Low heron above the ripple')[j]
  torso=Mesh();wing=Mesh();head=Mesh();legs=Mesh()
  a=(E+Z*.25).normalized();up=a.cross(Y).normalized()
  torso.egg(p(-.045,0,.729 if j==0 else .688),a,Y,up,.325*m,.140*m,.194*m,lambda k,q:1 if q in range(15,22) else 0)
  torso.egg(p(.145,0,.787 if j==0 else .721),a,Y,up,.187*m,.116*m,.143*m,1,24,13)
  for s in (-1,1):
   for k in range(8):
    v=k/7
    P0=p(.052-v*.061,s*(.101+.014*v),.795-.109*v-(.024 if j else 0))
    P1=p(-.329-.064*sin(pi*v*.78),s*(.048+.055*v),.651-.063*v-(.024 if j else 0))
    n=(P0-P1).normalized();d=n.cross(Y).normalized()
    wing.egg((P1+P0)*.5,n,Y,d,(P0-P1).length*.54,.0175*m,.0428*m,2 if k>4 else 3,16,13,.67)
   for k in range(6):
    v=k/5
    Q=p(.042-v*.215,s*(.129+.011*sin(pi*v)*m),.801-.024*v-(.026 if j else 0))
    n=(E+Z*.26).normalized();d=n.cross(Y).normalized()
    wing.egg(Q,n,Y,d,.086*m,.0171*m,.055*m,4 if k<2 else 3,22,12,.78)
  for k in range(5):
   v=k-2;u=(E+Z*.24+Y*v*.05).normalized();t=u.cross(Y).normalized()
   wing.egg(p(-.352,.027*v,.663-(.026 if j else 0)),u,Y,t,.186*m,.024*m,.0205*m,2 if k in (0,4) else 11,18,13,.74)
  neck0=[(.092,0,.812),(.211,0,.925),(.184,0,1.036),(.112,-.003,1.155),(.148,-.007,1.258),(.274,-.007,1.290)] if j==0 else [
        (.088,0,.768),(.232,0,.842),(.345,0,.816),(.441,-.011,.710),(.528,-.021,.652),(.583,-.025,.635)]
  neck=curve([p(*q)for q in neck0])
  L=len(neck)-1
  rr=[m*(.110*exp(-i/L*3.95)+.034+.009*cos(i/L*5.4))for i in range(L+1)]
  head.tube(neck,rr,lambda i,k:0 if k>8 else 1,25,Y,.94)
  top=(E+Z*(.065 if j==0 else -.36)).normalized();up=top.cross(Y).normalized()
  cen=p(*neck0[-1]);cen+=top*.034*m
  head.egg(cen,top,Y,up,.126*m,.059*m,.065*m,0,27,15)
  q=cen+top*.083*m-up*.021*m
  head.tube([q+top*f*m for f in (0,.066,.157,.214,.251)],[r*m for r in (.031,.021,.013,.0072,.0017)],lambda i,k:5 if i<3 else 6,15,Y,.85)
  head.tube([q+top*(f*m)-up*.0028*m for f in (.050,.124,.195,.244)],[.0025*m]*4,6,9,Y)
  for s in (-1,1):
   o=cen+top*.044*m+Y*(s*.0545*m)+up*.014*m
   head.egg(o,top,Y,up,.0215*m,.0105*m,.0174*m,6,20,11)
   head.egg(o+Y*(s*.0060*m),top,Y,up,.0135*m,.0062*m,.0134*m,9,22,11)
   head.egg(o+Y*(s*.0105*m)+top*.0022*m,top,Y,up,.006*m,.0034*m,.0065*m,10,16,9)
  for i in range(3):
   D=i-1
   st=cen-top*.079*m+Y*(D*.025*m)+up*.034*m
   pts=curve([st,st-top*.076*m+up*.009*m,st-top*.155*m-up*.021*m+Y*(D*.009*m),st-top*(.201-.023*i)*m-up*.035*m])
   head.tube(pts,[m*(.008*(1-i/(len(pts)-1))+.0013) for i in range(len(pts))],4,9,Y)
  for k,g in enumerate(ankle):
   g=P3(g.x,g.y,ground(g.x,g.y)+.011)
   a0=p(.041 if k==0 else -.042,.063 if k==0 else -.071,.618 if j==0 else .593)
   a1=p(-.087 if k==0 else -.011,.078 if k==0 else -.088,.368 if j==0 else .344)
   a2=g+Z*(.139 if k==0 else .109)*m
   legs.tube(curve([a0,a1,a2,g],7),[m*(.0105+.013*(1-s/21)**3)for s in range(22)],7,13,Y)
   # Four tapering toes settle individually on the old stone.
   for i,L in enumerate(feet(j)[4*k:4*k+4]):
    legs.tube(L,[m*(.0093-.0056*v/8)for v in range(9)],lambda a,b:7 if a<7 else 8,9,Y)
  for key,Q in [('closed body and shoulder',torso),('folded layered flight feathers',wing),('sculpted S-neck and head',head),('four-toed feet and long tarsi',legs)]:
   Q.export(f'{N} | {key}',C,M)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==8,len(obs)
 H=bvh(obs,R);T=bvh([o for o in obs if 'four-toed feet' in o.name],R)
 root=clear=0
 for j in range(2):
  for L in feet(j):
   for J in (0,2,4,6,8):
    p=L[J];g=ground(p.x,p.y)
    q=T((p.x,p.y,g+.055),(0,0,-1),.063)
    assert q and g+.002<q[0][2]<g+.048,(j,J,p,g,q)
    wet=W((p.x,p.y,6),(0,0,-1),8);assert not wet or wet[0][2]<g-.03
    root+=1
 for x1,x2,y1,y2 in ((110.55,112.18,16.00,17.62),(117.62,120.0,15.6,21.7),(114.65,115.02,17.21,19.01)):
  for i in range(17):
   for j in range(16):
    x=x1+(x2-x1)*i/16;y=y1+(y2-y1)*j/15
    assert not H((x,y,6),(0,0,-1),9),(x,y);clear+=1
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1e-7 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
  if 'feet' not in o.name:
   for i,v in enumerate(o.data.vertices):
    if i%11:continue
    x,y,z=v.co;g=ground(x,y);assert z>g+.045,(o.name,x,y,z,g)
 return dict(stage='S498',closed_mesh_batches=len(obs),heron_figures=2,fitted_toe_probes=root,clear_water_and_bench_probes=clear,old_mesh_digest=digest())
from math import exp
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S498 Eastern tide herons']='Two different heron silhouettes with ground-fitted toes, folded primaries, and naturally arched necks on the original rock bench. No changes to pool or sea.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
