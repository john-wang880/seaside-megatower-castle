"""S518 northeast fault-side spurs."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S518 | '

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
R=((85.13,90.51),(74.90,77.91),(.2,31.0))
terrain=('V010 | headland','V008 | coastal rock')
G=bvh([o for o in old if o.name.startswith(terrain)],R)
E=bvh([o for o in old if not o.name.startswith(terrain+('Open sea |','Broken coastal surf','Distant ocean to the horizon'))],R)
def ground(x,y):
 a=G((x,y,30.8),(0,0,-1),30.4);assert a,(x,y)
 return a[0][2]
D=[
 ('Southern splintered rib',85.78,89.73,75.585,75.635,.54,1.64,.40),
 ('Northern fault-side rib',85.53,89.224,77.15,77.23,.48,1.97,2.18)]
def ramp(a,b,x):
 q=min(1,max(0,(x-a)/(b-a)));return q*q*(3-2*q)
def geom(d,t,u):
 n,x0,x1,y0,y1,width,peak,p=d
 env=max(0,sin(pi*t))**.62
 x=x0+(x1-x0)*t+.14*env*u+.08*sin(3*pi*t+p)*env
 y=y0+(y1-y0)*t+.079*sin(2*pi*t+p)+width*(.61+.39*env)*(1+.09*sin(11*t+p))*u
 g=ground(x,y)
 shift=.088*sin(9.3*t+p)+.078*cos(t*17+p)
 v=max(-1.0,min(1.,u+shift))
 lens=(1-u*u)**.82
 lip=(.72+.28*ramp(-.68,-.24,v))*(1-.25*ramp(.41,.90,v))
 # Interrupted fracture bands flatten and restart the rock edge along the slope.
 tooth=.78+.146*cos(5.8*pi*t+p)+.069*sin(14*pi*t+p+v*1.1)
 cap=env*lens*lip*tooth*peak
 z=g+cap-.081*abs(u)**8-.067*(1-env)
 return x,y,z,g
def build():
 C=bpy.data.collections.new(P+'Northeast shore | paired fracture spurs');S.collection.children.link(C);M=[]
 for n,c,r in [('Slate shadow seam',(.145,.189,.191),.80),('Green grey bedrock',(.280,.337,.309),.86),('Pale slate on broken ridge',(.417,.435,.392),.85),('Blue-grey split face',(.251,.321,.346),.8),('Oxide traces in fractured bed',(.409,.347,.262),.86)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;M.append(m)
 for d in D:
  name=P+d[0];N=110;Q=30;V=[];F=[];K=[]
  for lower in (0,1):
   for i in range(N+1):
    for j in range(Q+1):
     x,y,z,g=geom(d,i/N,j/Q*2-1)
     V.append((x,y,g-.29 if lower else z))
  L=(N+1)*(Q+1)
  def face(f,k):F.append(tuple(f));K.append(k)
  for i in range(N):
   t=(i+.5)/N
   for j in range(Q):
    a=i*(Q+1)+j;b=a+Q+1;u=(j+.5)/Q*2-1;f=d[-1]
    w=u+.13*sin(18*t+f)+.07*cos(34*t+f)
    if w<-.68 or (u>.45 and i%29==8):k=0
    elif 0.075<abs(w-.05)<.151:k=2
    elif .45<w<.57 and .19<t<.84 and i%17<12:k=4
    else:k=3 if w>.08 else 1
    face((a,a+1,b+1,b),k);face((a+L,b+L,b+1+L,a+1+L),0)
  per=list(range(Q+1))+[i*(Q+1)+Q for i in range(1,N+1)]+[N*(Q+1)+j for j in range(Q-1,-1,-1)]+[i*(Q+1) for i in range(N-1,0,-1)]
  for a,b in zip(per,per[1:]+per[:1]):face((a+L,b+L,b,a),0)
  me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();assert not me.validate()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  C.objects.link(bpy.data.objects.new(name,me))
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==2
 H=bvh(obs,R);oldclear=edges=gap=0;risings=[];falls=[]
 for d in D:
  o=bpy.data.objects[P+d[0]];bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous and e.calc_length()>1e-6 for e in bm.edges) and bm.calc_volume(signed=True)>.2,o.name;bm.free()
  peak=0
  for i in range(1,71):
   for j in range(25):
    u=j/12-1;x,y,z,g=geom(d,i/71,u)
    assert g>1.45,(d,x,y,g)
    q=E((x,y,30.8),(0,0,-1),30.4)
    assert not q or q[0][2]<g-.027,(d,i,j,x,y,z,g,q)
    oldclear+=1
    if j in (0,24):assert -.155<z-g<-.070;edges+=1
    peak=max(peak,z-g)
  fall=geom(d,.045,0)[3]-geom(d,.955,0)[3]
  assert peak>.93 and fall>8,(d,peak,fall)
  risings.append(round(peak,3));falls.append(round(fall,3))
 for i in range(79):
  x=85.41+i*.054
  for y in (76.28,76.34,76.40,76.46):
   assert not H((x,y,30.8),(0,0,-1),30.5),(x,y);gap+=1
 return dict(stage='S518',closed_bedded_ribs=len(obs),retained_fault_gap_rays=gap,buried_margin_probes=edges,older_geom_separation_probes=oldclear,crest_relief_m=risings,cliff_fall_under_each_rib_m=falls,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S518 Northeast fault-side spurs']='Paired shelf-rooted slate ribs descend the seaward slope between older bands. The unfilled cleft, shoreline and existing formations are preserved.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
