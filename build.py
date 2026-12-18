"""S449 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S449 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify=sys.argv[-1]=='verify'
R=((108.6,123.2),(11.1,25.1),(-5,8))
E=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in E if o.name.startswith(('V008 |','S363 |'))],R)
W=bvh([o for o in E if o.name.startswith('S250 |')],((106.8,112.45),(15.6,18.95),(1.0,4.0)))
BANDS=((112.53,7.16,14.67,1.53,.27,2.28),(113.08,6.20,21.60,1.31,-.35,2.12))
def coords(i,u,v):
 x,l,y,b,t,H=BANDS[i]
 X=x+l*u+.12*sin(pi*v)+.19*v*v-.03*cos(4.9*v+.55*i)*sin(pi*u)
 hw=(.84+.13*sin(pi*u)+.13*sin(2.3*u+.62*i))
 Y=y+t*u+b*hw*v+.32*sin(4.6*u+.7*i)*u+.17*v*v*sin(6.6*u+i)
 return X,Y
def old(x,y):return G((x,y,7),(0,0,-1),12)
def ztop(i,u,v):
 X,Y=coords(i,u,v);q=old(X,Y)
 base=(1-u)**1.05*BANDS[i][5]-.17
 edge=.33*abs(v)**3+.28*abs(v)**6
 lead=.11*sin(12*pi*u+4.7*v+i)+.085*sin(4.7*pi*u+9.0*v)+.035*cos(14*u+15*v+i)
 # Two gently dipping bedding planes with asymmetric jointed steps.
 pitch=u+.06*sin(3.7*v+.24*i)+.035*v*v
 for s,d in ((.30,.025),(.61,.026),(.81,.029)):lead-=.091*(1+math.tanh((pitch-s)/d))
 zz=base-edge+lead
 if q and q[0][2]>.44:zz=min(zz,q[0][2]-.074+(.16*sin(2*pi*u))*(.61+.39*cos(pi*v)))
 return zz
def build():
 C=bpy.data.collections.new(P+'Eastern slate pools | exterior wave-planed shoulders and open gutter');S.collection.children.link(C)
 M=[]
 for n,c in [('Open-water dark submerged stone',(.121,.187,.209)),('Blue wet slate',(.176,.265,.283)),('Deep charcoal band',(.237,.308,.317)),('Satin grey slate',(.315,.376,.373)),('Dull lilac slate',(.325,.361,.377)),('Raised weather edge',(.420,.445,.416)),('Pale quartz seam',(.555,.538,.472)),('Oxidized dark ochre seam',(.344,.261,.208))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.74;M.append(m)
 for i in range(2):
  U,V=75,31;N=(U+1)*(V+1);a=V+1;Pts=[];F=[];K=[]
  for layer in (0,1):
   for j in range(U+1):
    u=j/U
    for k in range(V+1):
     v=2*k/V-1;X,Y=coords(i,u,v)
     zz=ztop(i,u,v) if layer else -2.42+.25*u+.089*sin(v*pi+i)
     Pts.append((X,Y,zz))
  for j in range(U):
   for k in range(V):
    x=j*a+k;y=x+a;u=(j+.5)/U;v=2*(k+.5)/V-1
    F.extend(((x,x+1,y+1,y),(N+x,N+y,N+y+1),(N+x,N+y+1,N+x+1)))
    z=ztop(i,u,v);t=9.4*u+.39*v+.21*sin(4.1*v)+.35*i;line=t-math.floor(t)
    k0=1 if z<-.12 else 2 if z<.27 else 6 if line<.10 and z>.34 else 7 if .11<line<.18 and i==0 else (3,4,5,3)[int(t//1)%4]
    K.extend((0,k0,k0))
  L=list(range(a))+[j*a+V for j in range(1,U+1)]+[U*a+k for k in range(V-1,-1,-1)]+[j*a for j in range(U-1,0,-1)]
  for x,y in zip(L,L[1:]+L[:1]):F.append((x,y,y+N,x+N));K.append(1 if min(Pts[x+N][2],Pts[y+N][2])>.02 else 0)
  n=P+f'{"South" if i==0 else "North"} | low wave-cut shoulder with parallel bedding'
  me=bpy.data.meshes.new(n);me.from_pydata(Pts,[],F);me.update()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(n,me);C.objects.link(ob)
def qa():
 N=[o for o in S.objects if o.name.startswith(P)];assert len(N)==2
 T=bvh(N,R);stats=[];seas=pools=0
 for o in N:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>23.0,o.name;bm.free()
 for i in range(2):
  fit=coast=rock=0
  for u in (.08,.16,.26,.35,.45,.57,.68,.77,.86,.93):
   for v in (-.78,-.60,-.42,-.24,0,.22,.44,.61,.77):
    x,y=coords(i,u,v);t=T((x,y,7),(0,0,-1),12)
    near=[ztop(i,j/75,2*k/31-1) for j in range(int(u*75)-1,int(u*75)+3) for k in range(int((v+1)*15.5)-1,int((v+1)*15.5)+3)]
    assert t and min(near)-.02<t[0][2]<max(near)+.02,(i,u,v,t,min(near),max(near))
    fit+=1;q=old(x,y)
    if q and q[0][2]>.75:
     if q[0][2]>1.36:assert t[0][2]<q[0][2]+.145,(i,u,v,t,q)
     if q[0][2]>t[0][2]:rock+=1
    if not q and t[0][2]>-.26:coast+=1
  assert coast>=8 and rock>=5,(i,coast,rock)
  stats.append(dict(shoulder=i+1,sculpted_bedding_samples=fit,offboard_wave_bench_samples=coast,old_rock_exposed_samples=rock))
 for x0,x1,y0,y1 in ((107.38,109.72,16.42,18.18),(110.76,111.96,16.30,17.31)):
  for j in range(6):
   for k in range(5):
    x=x0+(x1-x0)*(j+.24)/6;y=y0+(y1-y0)*(k+.35)/5
    p=W((x,y,4),(0,0,-1),2.1)
    if not p or 'retained water' not in p[1]:continue
    assert not T((x,y,7),(0,0,-1),12),(x,y);pools+=1
 assert pools>40
 for y in (11.35,11.82,12.12,17.84,18.44,19.11,19.69,23.48,24.17):
  for x in (112.9,113.6,114.45,115.73,116.91,117.4,118.15,119.35,120.05,121.10,121.85):
   assert not T((x,y,7),(0,0,-1),12),(x,y);seas+=1
 return dict(stage='S449',closed_shoreline_bodies=len(N),topographic_surveys=stats,retained_pool_water_samples=pools,unchanged_open_water_or_gap_samples=seas,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
w=qa();assert w['old_mesh_digest']==d
if not verify:
 S['S449 eastern slate pool shoulders']='Two tide-worn, layered rock shoulders broaden the pool outflow coast while leaving an open water gutter and the two existing inset pools intact.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(w,indent=2)+'\n')
