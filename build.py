"""S459 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S459 | '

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
from math import sin,cos,tau
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv

def build():
 C=bpy.data.collections.new(P+'Kitchen | oak and fired clay dry-ingredient cabinet');S.collection.children.link(C)
 M=[]
 for label,col,metal in [
  ('Toasted end grain',(.32,.188,.101),0),('Warm oiled oak',(.468,.304,.164),0),('Pale rubbed edge',(.598,.417,.237),0),
  ('Blue green glaze',(.128,.364,.344),.06),('Unglazed clay rim',(.639,.449,.299),0),('Pale oat slip',(.64,.615,.455),0),
  ('Dark bronze hardware',(.286,.209,.105),.55),('Bright worn bronze',(.508,.363,.143),.64),('Dusty sea blue glaze',(.267,.494,.571),.05),
  ('Dried rosemary green',(.301,.337,.184),0),('Deep thyme blue',(.269,.289,.209),0),('Dried bay pale green',(.445,.468,.275),0),
  ('Honey kneaded wax',(.663,.497,.212),0),('Deep natural wood',(.259,.154,.075),0)]:
  m=bpy.data.materials.new(P+label);m.diffuse_color=(*col,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*col,1);q.inputs['Metallic'].default_value=metal;q.inputs['Roughness'].default_value=.38 if metal or len(M) in (3,8) else .76;M.append(m)
 def obj(name,V,F,K):
  me=bpy.data.meshes.new(P+name);me.from_pydata([world(*p) for p in V],[],F)
  for m in M:me.materials.append(m)
  for f,k in zip(me.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(P+name,me);C.objects.link(ob)
 def prism(name,rings,cap=1,side=1):
  N=len(rings[0]);V=sum(rings,[]);F=[tuple(range(N))];K=[cap]
  for j in range(len(rings)-1):
   for i in range(N):
    a=j*N+i;b=j*N+(i+1)%N;F.append((a,b,b+N,a+N));K.append(side(i,j) if callable(side) else side)
  F.append(tuple((len(rings)-1)*N+i for i in range(N)));K.append(cap);obj(name,V,F,K)
 def block(name,x,u,y,v,z,w,k,r=.012,edge=2):
  b=min(r,(u-x)/5,(v-y)/5,(w-z)/4);g=.49*b
  def ring(a,c,d,e,f):return [(a+b,d,f),(c-b,d,f),(c,d+b,f),(c,e-b,f),(c-b,e,f),(a+b,e,f),(a,e-b,f),(a,d+b,f)]
  prism(name,[ring(x+g,u-g,y+g,v-g,z),ring(x,u,y,v,z+g),ring(x,u,y,v,w-g),ring(x+g,u-g,y+g,v-g,w)],k,lambda i,j:edge if j!=1 else k)
 def tile(name,x,y,z,size,key):
  prism(name,[[(x-size,y,z),(x,y,z-size),(x+size,y,z),(x,y,z+size)],[(x-size,y+.004,z),(x,y+.004,z-size),(x+size,y+.004,z),(x,y+.004,z+size)]],key,7)
 def pot(name,x,y,z,s,h,key,orientation=0.):
  r=[(.46,0),(.78,.021),(.868,.13),(1,.35),(.936,.65),(.734,.84),(.70,.93),(.79,.94),(.79,1),(.604,1),(.604,.93),(.585,.88),(.49,.74),(.38,.27),(.31,.125)]
  rings=[[(x+s*a*cos(tau*j/28+orientation),y+s*a*sin(tau*j/28+orientation),z+h*b) for j in range(28)] for a,b in r]
  prism(name,rings,4,lambda i,j:(key if i%7 else 5) if j in (2,3,4,5) else 4 if j>=6 or j==0 else key)
 def knob(name,x,y,z,r,k):
  p=[(.61,-.006),(.92,0),(1,.014),(.69,.035),(.45,.04)]
  prism(name,[[(x+r*a*cos(tau*j/16),y+b,z+r*a*sin(tau*j/16)) for j in range(16)] for a,b in p],k,k)
 # Footed insert, not a cut into the old stone or shelf.
 for i,x in enumerate((.03,.697)):
  for j,y in enumerate((.025,.296)):
   block(f'Floating oak foot {i+1}-{j+1}',x,x+.063,y,y+.072,-.002,.035,0,.012,2)
 block('Full base rail and drawer runway',.008,.767,.002,.378,.034,.064,1,.012)
 block('Dovetailed left stile',.015,.051,.003,.347,.061,.427,1)
 block('Dovetailed right stile',.726,.762,.003,.347,.061,.427,1)
 block('Rear boarded cabinet cleat',.047,.728,.003,.031,.060,.427,13)
 block('Continuous open upper well shelf',.043,.734,.018,.341,.193,.220,1)
 block('Lip stops small pots behind rounded front trim',.043,.734,.328,.369,.214,.246,0)
 block('Top board carries carved shell canopy',.012,.765,.009,.358,.421,.453,1)
 block('Light carved apron behind ridge',.034,.743,.328,.374,.405,.437,1)
 for i,x in enumerate((.273,.501)):
  block(f'Drawer stop divider {i+1}',x,x+.019,.016,.338,.062,.194,0)
 for i,x in enumerate((.124,.385,.646)):
  uu=(0,.030,0)[i]
  X=x-.103;Z=x+.103
  block(f'Drawer {i+1} oak bottom',X,Z,.044+uu,.315+uu,.067,.080,1,.006)
  for j,k in enumerate((X,Z-.017)):
   block(f'Drawer {i+1} raised side {j+1}',k,k+.017,.046+uu,.321+uu,.079,.158,0,.006)
  block(f'Drawer {i+1} rear stop',X+.015,Z-.015,.042+uu,.06+uu,.078,.151,0,.007)
  block(f'Drawer {i+1} solid rounded front',X-.007,Z+.007,.312+uu,.345+uu,.071,.178,1,.012)
  block(f'Drawer {i+1} fired clay marking plate',x-.075,x-.023,.343+uu,.349+uu,.097,.155,3 if i!=1 else 8,.004,7)
  for j in range(i+1):
   tile(f'Drawer {i+1} ingredient identifying stamp {j+1}',x-.069+j*.015,.348+uu,.126,.0058,5)
  knob(f'Drawer {i+1} cast bronze pull',x+.027,.345+uu,.125,.026,6)
 for i,x in enumerate((.141,.379,.620)):
  y=.172+(.022 if i%2 else 0);h=(.143,.152,.125)[i];r=(.065,.076,.072)[i]
  pot(f'Fired jar {i+1} | true hollow clay body',x,y,.219,r,h,[3,8,5][i],i*.169)
  if i!=1:
   p=[(.76,-.006),(.96,0),(1,.012),(.85,.022),(.31,.026),(.23,.038),(.23,.046),(.11,.051)]
   prism(f'Fired jar {i+1} | removable stepped lid', [[(x+r*a*cos(tau*j/28),y+r*a*sin(tau*j/28),.219+h+b) for j in range(28)] for a,b in p],4,3 if i==0 else 5)
  else:
   for j in range(13):
    a=j*2.399; rr=r*(.12+.42*((6*j)%13)/13);X=x+rr*cos(a);Y=y+rr*sin(a)
    b=.008+(j%3)*.002;zz=.219+h-.031+.001*(j%5)
    prism(f'Pinch of bay and thyme leaf {j+1}', [[(X+f*b*cos(tau*k/7),Y+.54*f*b*sin(tau*k/7),zz+z) for k in range(7)] for f,z in ((.52,-.002),(1,.001),(.28,.004))],9+j%3,9+j%3)
 for i in range(9):
  x=.103+.070*i;tile(f'Enamel canopy tessera {i+1}',x,.374,.418,.013 if i!=4 else .018,3 if i%2 else 8)
 for i,x in enumerate((.035,.742)):
  for z in (.067,.414):knob(f'Rebated brass front pin {i}',x,.351,z,.008,7)

def world(x,y,z):return (27.92+x,42.235+y,30.782+z)
R=((27.78,28.76),(42.14,43.53),(30.26,31.36))
old=[o for o in S.objects if not o.name.startswith(P)]
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)>=61
 for o in V:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>8e-9,o.name;b.free()
  assert all(27.91<v.co.x<28.69 and 42.232<v.co.y<42.656 and 30.779<v.co.z<31.238 for v in o.data.vertices),o.name
 A=bvh([o for o in old if o.name.startswith('S101 |')],R);T=bvh(V,R)
 supported=0
 for x in (.05,.077,.722,.748):
  for y in (.042,.068,.318,.350):
   q=A(world(x,y,.001),(0,0,-1),.04);t=T(world(x,y,-.004),(0,0,1),.028)
   assert q and 'wall built-in storage shelf' in q[1] and abs(q[0][2]-30.782)<2e-5 and t and 'oak foot' in t[1],(q,t)
   supported+=1
 approach=0
 for x in (.02,.14,.26,.39,.52,.65,.76):
  for z in (-.46,-.35,-.20,.0,.11,.23,.45):
   assert not T(world(x,1.21,z),(0,-1,0),.775),(x,z)
   approach+=1
 drawer=0
 for i,x in enumerate((.124,.385,.646)):
  for u in (-.055,-.01,.060):
   for z in (.087,.115,.165):
    q=T(world(x+u,.405,z),(0,-1,0),.14);assert q and f'Drawer {i+1}' in q[1],q;drawer+=1
 for x in (.14,.38,.62):
  q=A(world(x,.17,.459),(0,0,-1),.455)
  assert not q or 'wall built-in storage shelf' in q[1],q
 hole=T(world(.379,.194,.398),(0,0,-1),.19)
 assert hole and hole[0][2]<31.128 and 'jar 2' in hole[1],hole
 return dict(stage='S459',closed_parts=len(V),foot_to_original_shelf_checks=supported,drawer_face_probes=drawer,unobstructed_prep_approach=approach,central_jar_inner_surface_z=hole[0][2],old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S459 kitchen condiments']='Footed oak condiment cabinet fits the cool end of the original upper prep shelf. Three marked drawers and three hollow fired jars.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
