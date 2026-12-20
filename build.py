"""S514 western abrasion benches."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S514 | '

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
R=((-282,-268),(-65,-41),(-4,18));old=[o for o in S.objects if not o.name.startswith(P)]
terrain=('V002 | western headland',)
G=bvh([o for o in old if o.name.startswith(terrain)],R)
E=bvh([o for o in old if not o.name.startswith(terrain+('Open sea |','Broken coastal surf','V010 | headland'))],R)
def ground(x,y):
 h=G((x,y,18),(0,0,-1),22);assert h,(x,y)
 return h[0][2]
fields=[
 ('Southern lower abrasion slab',-62.65,-52.68,-276.43,-276.53,1.84,1.72,1.07,.31),
 ('Northern lower abrasion slab',-50.64,-43.1,-274.44,-273.55,.74,.91,.99,1.14),
 ('Continuous inner weathering shoulder',-63.80,-41.82,-272.56,-270.20,1.46,1.31,1.34,2.06)]
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def morph(spec,t,u):
 name,lo,hi,l,r,w0,w1,H,seed=spec
 bell=max(0,sin(pi*t))**.56
 dx=l+(r-l)*t+.38*sin(2*pi*t+seed)+.20*sin(5.2*pi*t+seed)*bell
 w=((1-t)*w0+t*w1)*(.55+.45*bell)*(.99+.11*cos(8.8*t+seed))
 if seed==1.14:dx=max(dx,-275.06+w)
 x=dx+w*u
 y=lo+(hi-lo)*t+bell*u*(.47+.17*sin(8*t+seed))
 g=ground(x,y)
 lead=-.72+.10*sin(22*t+seed)+.064*sin(65*t+seed)
 cap=smooth(-.96,lead,u)*(1-smooth(-.37,.93,u))
 breaks=.83+.11*cos(12*pi*t+seed)+.06*sin(27*pi*t+.78*u)
 # A darker, sharply exposed ocean-facing scarp grades into the inland bed.
 lift=H*bell*cap*breaks
 top=g+lift-(1-bell)*.052-(abs(u)**7)*.073
 return x,y,top,g
def build():
 C=bpy.data.collections.new(P+'West headland | wave-cut bedding benches');S.collection.children.link(C)
 M=[]
 for n,c,r in [('Water-polished slate notch',(.139,.214,.222),.57),('Blue-grey bedrock',(.273,.341,.361),.86),('Salt pale cleavage plane',(.403,.426,.419),.81),('Pine green slate weathering',(.276,.347,.296),.92),('Muted oxide seam',(.387,.326,.260),.88)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
  M.append(m)
 for idx,sp in enumerate(fields):
  N=95 if idx==2 else 68;Q=30;V=[];F=[];K=[]
  for layer in (0,1):
   for i in range(N+1):
    for j in range(Q+1):
     t=i/N;u=j/Q*2-1;x,y,z,g=morph(sp,t,u)
     V.append((x,y,g-.27 if layer else z))
  L=(N+1)*(Q+1)
  def f(v,m):F.append(tuple(v));K.append(m)
  for i in range(N):
   t=(i+.5)/N
   for j in range(Q):
    a=i*(Q+1)+j;b=a+Q+1;u=(j+.5)/Q*2-1
    ripple=u-.06*sin(21*t+idx)-.046*cos(38*t+idx)
    if ripple<-.62:m=0
    elif -.60<ripple<-.48:m=2 if i%21 not in (11,12) else 1
    elif -.31<ripple<-.21 and (.09<t<.41 or .51<t<.82):m=4
    else:m=3 if ripple>.17 or (i//8+2*j)%11==3 else 1
    f((a,a+1,b+1,b),m);f((a+L,b+L,b+1+L,a+1+L),1)
  perimeter=list(range(Q+1))+[i*(Q+1)+Q for i in range(1,N+1)]+[N*(Q+1)+j for j in range(Q-1,-1,-1)]+[i*(Q+1) for i in range(N-1,0,-1)]
  for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):f((a+L,b+L,b,a),0)
  name=P+sp[0];me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update()
  assert not me.validate()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  o=bpy.data.objects.new(name,me);C.objects.link(o)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==3
 B=bvh(obs,R);buried=oldclear=0; rises=[]
 for idx,sp in enumerate(fields):
  o=bpy.data.objects[P+sp[0]];bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in bm.edges) and bm.calc_volume(signed=True)>.2,o.name
  bm.free();peak=0;r=0
  for i in range(1,54):
   for j in range(21):
    u=j/10-1;x,y,z,g=morph(sp,i/54,u)
    if j in (0,20):
     assert -.14<z-g<-.05;buried+=1
    else:
     peak=max(peak,z-g)
    e=E((x,y,17.9),(0,0,-1),21.7)
    assert not e or e[0][2]<g-.035,(sp[0],i,j,tuple(round(v,4) for v in (x,y,z,g)),e)
    oldclear+=1
  assert .65<peak<1.45,(sp,peak)
  rises.append(round(peak,3))
 # Both lower benches stop at a true exposed break; the upper shoulder stays uphill.
 A=bvh([o for o in obs if 'lower abrasion' in o.name],R)
 gap=0
 for y in (-52.57,-52.14,-51.72,-51.31,-50.83):
  for i in range(50):
   x=-278.6+.095*i
   assert not A((x,y,17.7),(0,0,-1),21.5),(x,y);gap+=1
 return dict(stage='S514',closed_embedded_benches=len(obs),separate_lower_benches=2,clear_reentrant_gap_probes=gap,buried_edge_probes=buried,existing_surface_clearance_probes=oldclear,peak_relief_m=rises,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S514 West headland abrasion benches']='Two parted lower wave-weathered ledges and one higher blue-slate shoulder. Existing shoreline and walking routes remain unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
