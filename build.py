"""S509 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S509 | '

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
R=((22.54,24.045),(39.42,41.04),(28.807,31.29))
old=[o for o in S.objects if not o.name.startswith(P)]
Floor=bvh([o for o in old if o.name.startswith(('S117 | zero-rise','S211 | Paving','S211 | Continuous'))],R)
O=bvh(old,R)
Z0=29.005
Y=[(39.565,40.202),(40.277,40.911)]
Ylegs=(39.616,40.2395,40.852)
def batches():return [[],[],[],[]]
def add(a,vs,fs,mi):
 w=len(a[0]);a[0].extend(vs);a[1].extend(tuple(i+w for i in f) for f in fs);a[2].extend([mi]*len(fs))
def profile(a,p,lo,hi,mi,axis='y'):
 k=len(p)
 if axis=='y':v=[(u,t,z) for t in (lo,hi) for u,z in p]
 else:v=[(x,y,t) for t in (lo,hi) for x,y in p]
 f=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
 add(a,v,f,mi)
def cutbox(a,x,X,y,Y,z,Z,mi,c=.018):
 c=min(c,.25*(X-x),.25*(Y-y))
 profile(a,[(x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c)],z,Z,mi,'z')
def build():
 col=bpy.data.collections.new(P+'Raised ventilated stone and oak receiving deck');S.collection.children.link(col)
 mats=[]
 for n,rgb in [
  ('shellstone',(.448,.405,.329)),('pale abrasion arris',(.572,.509,.385)),('aged oak',(.269,.136,.065)),
  ('end grain',(.169,.085,.046)),('olive waxed oak',(.329,.210,.096)),
  ('deep blue-green faience',(.078,.281,.264)),('pegged dull bronze',(.406,.283,.134))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);mats.append(m)
 def mesh(name,a):
  me=bpy.data.meshes.new(P+name);me.from_pydata(a[0],[],a[1]);me.update();assert not me.validate()
  for m in mats:me.materials.append(m)
  for q,i in zip(me.polygons,a[2]):q.material_index=i
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
  ob=bpy.data.objects.new(P+name,me);col.objects.link(ob)
 a=batches()
 for i,y in enumerate(Ylegs):
  # Profile follows an arcade: tied over the crown, clear at foot for air and sweeping.
  x,X=23.354,23.889;L,U=23.445,23.786
  arc=[(.5*(L+U)+.5*(U-L)*cos(k*pi/22),29.049+.107*sin(k*pi/22)) for k in range(23)]
  p=[(x+.024,Z0),(x,Z0+.025),(x+.018,29.17),(x+.052,29.194),(X-.026,29.194),(X,29.177),(X,Z0),(U,Z0),(U,29.049)]+arc[1:-1]+[(L,29.049),(L,Z0)]
  profile(a,p,y-.052,y+.052,0)
  for side in (-1,1):
   y0=y+side*.039
   cutbox(a,x-.004,x+.106,y0-.013,y0+.013,29.158,29.184,1,.007)
 mesh('Three arch-cut shellstone sleepers',a)
 for j,(y,Y1) in enumerate(Y):
  a=batches();m=2 if not j else 4
  for x,X in [(23.314,23.376),(23.823,23.883)]:
   cutbox(a,x,X,y,Y1,29.184,29.236,m,.021)
  for i in range(8):
   yo=y+.027+.0755*i
   cutbox(a,23.327,23.866,yo,yo+.054,29.231,29.273+(i%3)*.001,m if i%3 else 4,.012)
  # Two transverse braces beneath the rear/front rails and end-stop face.
  cutbox(a,23.786,23.875,y+.008,Y1-.008,29.218,29.291,3,.017)
  cutbox(a,23.308,23.335,y+.025,Y1-.025,29.201,29.223,3,.013)
  mesh(('Incoming' if not j else 'Kitchen-bound')+' raised open oak deck',a)
 a=batches()
 for j,(y,Y1) in enumerate(Y):
  c=(y+Y1)/2
  cutbox(a,23.298,23.316,c-.072,c+.072,29.195,29.225,5,.012)
  for p in ((c,) if j==0 else (c-.028,c+.028)):
   cutbox(a,23.294,23.299,p-.011,p+.011,29.203,29.217,6,.004)
 mesh('Recessed tideglaze bay marks and bronze pegs',a)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==4
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data)
  assert b.calc_volume(signed=True)>0 and all(e.is_manifold and e.is_contiguous for e in b.edges),o.name
  b.free()
  assert all(23.29<v.co.x<23.90 and 39.51<v.co.y<40.925 and 29.004<v.co.z<29.292 for v in o.data.vertices),o.name
 H=bvh(obs,R);stamp=arch=deck=slots=route=fold=oldclear=0
 for y in Ylegs:
  for x in (23.389,23.413,23.438,23.818,23.847,23.869):
   for i in range(11):
    yy=y-.038+.0074*i
    g=Floor((x,yy,29.154),(0,0,-1),.18)
    h=H((x,yy,28.985),(0,0,1),.081)
    assert g and h and 0<=g[0][2]-h[0][2]<.014,(x,yy,g,h)
    stamp+=1
  for i in range(8):
   x=23.526+i*.022
   for j in range(6):
    z=29.023+j*.009
    assert not H((x,y-.067,z),(0,1,0),.134),(x,y,z)
    arch+=1
 for y,Y1 in Y:
  for i in range(8):
   for j in range(13):
    xx=23.388+.029*j;yy=y+.045+.0755*i
    g=H((xx,yy,29.336),(0,0,-1),.14)
    assert g and 29.272<g[0][2]<29.277,(xx,yy,g)
    deck+=1
    q=O((xx,yy,29.291),(0,0,-1),.263)
    assert not q or q[0][2]<=29.0151,(xx,yy,q)
    oldclear+=1
    if i<7:
     yy=y+.091+.0755*i
     assert not H((xx,yy,29.334),(0,0,-1),.101),(xx,yy)
     slots+=1
 for i in range(27):
  y=39.445+.058*i
  for j in range(21):
   x=22.552+.036*j
   assert not H((x,y,31.11),(0,0,-1),2.1)
   route+=1
  for j in range(27):
   x=23.274+.023*j
   assert not H((x,y,30.63),(0,0,-1),1.325)
   fold+=1
 return dict(stage='S509',receiving_decks=2,nominal_gap_below_loading_board_m=.598,stone_bedding_probes=stamp,sleeper_opening_probes=arch,deck_bearing_probes=deck,vent_slot_probes=slots,approach_retained_probes=route,protected_ledge_zone_probes=fold,old_obstacle_probes=oldclear,prior_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['prior_mesh_digest']
if not verify:
 S['S509 Pantry ventilated receiving plinth']='Two open oak decks under the S283 loading ledge for low incoming and kitchen-bound baskets, a swept gap and three arch-cut grounded shellstone sleepers. No animation.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
