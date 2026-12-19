"""S482 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S482 | '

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
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-175,-164),(-85,-62),(12,27))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
def ground(x,y):
 h=G((x,y,26),(0,0,-1),14)
 assert h,(x,y);return h[0][2]
def mid(t):
 return -169.48-.34*sin(pi*t*1.28)+.39*t*t+.19*sin(pi*t*3.7)
def width(t,side):
 d=(.68+.44*(sin(2.5*pi*t+.7*side)**2))+.39*exp(-((t-.70)/.19)**2)
 y=-63.8-19.4*t
 if side==1:d*=1-.40*exp(-((y+70.7)/2.9)**4)
 else:d*=1-.49*exp(-((y+74.2)/1.7)**4)
 return d
def point(t,u,side):
 y=-63.8-19.4*t;c=mid(t);x=c+side*(.50+.08*cos(6.2*t)+u*width(t,side))
 g=ground(x,y)
 ratio=sin(pi*t)**.53
 h=ratio*(.27+.145*(sin(3.1*pi*t+.5*side)**2))*sin(pi*u)**1.25-.034
 h+=.034*sin(73*t+side*.9)*ratio*sin(pi*u)**2
 return x,y,g,h
def build():
 C=bpy.data.collections.new(P+'West lee | open sedge hollow');S.collection.children.link(C);M=[]
 for name,c in [('Wet peat',(.209,.237,.149)),('Moss lime green',(.328,.395,.217)),('Olive ground cover',(.271,.337,.181)),('Drying russet leaf tips',(.465,.339,.162)),('Bronze seed spikes',(.397,.289,.153)),('Blue green sedge',(.190,.330,.255)),('Spring sedge',(.354,.448,.238)),('Bedded gray sand',(.369,.341,.271))]:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.91;M.append(m)
 def ob(n,V,F,K):
  n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for p,k in zip(m.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(n,m);C.objects.link(o)
 N=152;B=24
 for side,name in ((-1,'Woodward continuous wet bank'),(1,'Meadowward continuous wet bank')):
  V=[];F=[];K=[]
  for i in range(N+1):
   for j in range(B+1):
    x,y,z,h=point(i/N,j/B,side);V.append((x,y,z+h))
  D=len(V);V.extend((x,y,ground(x,y)-.24) for x,y,z in V.copy())
  for i in range(N):
   for j in range(B):
    a=i*(B+1)+j;p=(a,a+B+1,a+B+2,a+1)
    F.extend([p,tuple(D+t for t in p[::-1])])
    j0=j+(2.4*sin(i*.14+side)+1.3*sin(i*.45+j*.25));K.extend([0 if j0<4.1 else (1 if j0<11 else (7 if j0>17 and sin(i*.19)>.64 else 2)),0])
  for i in range(N):
   for j in (0,B):
    a=i*(B+1)+j;F.append((a,a+D,a+D+B+1,a+B+1));K.append(0)
  for i in (0,N):
   for j in range(B):
    a=i*(B+1)+j;F.append((a,a+1,a+1+D,a+D));K.append(0)
  ob(name,V,F,K)
 for side,title in ((-1,'Woodward'),(1,'Meadowward')):
  V=[];F=[];C1=[];rng=Random(4820+side)
  groups=((.10,.20,18),(.25,.40,30),(.48,.64,23),(.68,.84,36),(.88,.95,9)) if side<0 else ((.09,.22,23),(.26,.34,13),(.43,.55,23),(.61,.77,30),(.81,.96,36))
  def sweep(points,radii,ns,m):
   a0=len(V);L=len(points)
   for i,(p,rr) in enumerate(zip(points,radii)):
    a=2*pi*i/L
    for j in range(ns):
     q=2*pi*j/ns
     V.append((p[0]+rr[0]*cos(q),p[1]+rr[1]*sin(q),p[2]+rr[2]*cos(q)))
   F.append(tuple(a0+j for j in range(ns-1,-1,-1)));C1.append(m)
   for i in range(L-1):
    for j in range(ns):
     k=(j+1)%ns;b=a0+i*ns;F.append((b+j,b+k,b+ns+k,b+ns+j));C1.append(m if i<L-2 else (3 if m!=4 and ((a0+j)%4==0) else m))
   F.append(tuple(a0+(L-1)*ns+j for j in range(ns)));C1.append(m)
  for na,nb,n in groups:
   for k in range(n):
    t=na+(nb-na)*(k+rng.uniform(.08,.92))/n;u=rng.uniform(.27,.79)
    x,y,z,h=point(t,u,side);base=z+h-.032;sc=rng.uniform(.78,1.32);ph=rng.uniform(0,2*pi)
    for j in range(5+rng.randrange(4)):
     a=ph+j*2.39996;rise=rng.uniform(.23,.43)*sc;d=rng.uniform(.085,.19)*sc;ux=cos(a);uy=sin(a)
     pts=[];v=[]
     for i in range(7):
      l=i/6
      pts.append((x+ux*d*l**1.43+.061*l*l,y+uy*d*l**1.43-.041*l*l,base+rise*(l-.28*l**3)))
      w=.014*sc*(1-.96*l);v.append((w,w*.64,.003*sc))
     sweep(pts,v,4,5 if rng.random()<.63 else 6)
    if k%3==0:
     g=rng.uniform(.39,.55)*sc
     sweep([(x,y,base),(x+.015,y-.013,base+.51*g),(x+.045,y-.035,base+g)],[(.005,.005,0),(.0036,.0036,0),(.002,.002,0)],6,6)
     for j in range(3):
      a=base+g*(.71+j*.121);s=.0095-.0017*j;X=x+.03+.008*j;Y=y-.02-.006*j
      sweep([(X-.004,Y,a-.014),(X,Y,a),(X+.004,Y-.003,a+.018)],[(s*.28,s*.28,0),(s,s,0),(s*.20,s*.20,0)],6,4)
  ob(title+' rooted sedge swaths with layered seed heads',V,F,C1)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==4,len(obs)
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
 T=bvh(obs,R);banks=[o for o in obs if 'continuous' in o.name];Bv=bvh(banks,R);bear=free=veget=0
 F=bvh([o for o in obs if 'sedge swaths' in o.name],R)
 for i in range(1,136):
  t=i/136
  for side in (-1,1):
   for u in (.12,.3,.5,.7,.88):
    x,y,z,h=point(t,u,side);a=Bv((x,y,z+1),(0,0,-1),1.4);b=Bv((x,y,z-.32),(0,0,1),.30)
    assert a and b and abs(a[0][2]-z-h)<.086 and b[0][2]<z-.16,(t,side,u,a,b);bear+=1
  for dx in (-.26,-.13,0,.13,.26):
   y=-63.8-19.4*t;x=mid(t)+dx;z=ground(x,y)
   assert not T((x,y,z+1.0),(0,0,-1),1.31),(x,y);free+=1
  for side in (-1,1):
   for u in (.38,.61):
    x,y,z,h=point(t,u,side)
    if a:=F((x,y,z+1),(0,0,-1),1.1):
     assert a[0][2]>=z-.10,(x,y,a);veget+=1
 assert veget>40,veget
 return dict(stage='S482',continuous_peat_banks=2,bank_length_m=19.4,rooted_sedge_clumps=241,confirmed_bank_bearings=bear,clear_channel_probes=free,vegetation_surface_probes=veget,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S482 West lee sedge hollow']='A 19.4-meter seasonal hollow winds through two low peat banks and irregular rooted sedge bands; center remains the exposed original slope, no water or flow simulated.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
