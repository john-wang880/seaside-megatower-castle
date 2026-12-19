"""S476 drift kelp on S449 outer bench."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S476 | '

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
from math import pi,sin,cos,sqrt
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((112.7,120.1),(12.85,23.3),(-2.6,4.8))
G=bvh([a for a in S.objects if a.name.startswith(('S449 |','V008 | coastal','S250 |','S363 |','S468 |'))],R)
def oldtop(x,y):
 q=G((x,y,4.75),(0,0,-1),7.2)
 return q if q and q[1].startswith('S449 | South') and q[0][2]>.14 else None
def plan():
 r=Random(476199);ret=[]
 for j,(x0,y0,l,w) in enumerate(((113.96,13.91,.37,.32),(114.91,15.23,.32,.41),(116.01,14.11,.43,.47))):
  dr=[]
  for _ in range(1700):
   if len(dr)==16:break
   th=r.uniform(0,2*pi);d=sqrt(r.random());x=x0+l*d*cos(th);y=y0+w*d*sin(th)
   if any((x-u[0][2][0])**2+(y-u[0][2][1])**2<.067**2 for u in dr):continue
   a=r.uniform(-.59,.65)+(.14 if j==0 else -.06);L=r.uniform(.54,1.19);wid=r.uniform(.049,.112);ph=r.uniform(0,2*pi)
   ca=cos(a);sa=sin(a);pts=[]
   for i in range(25):
    t=i/24;k=.09*sin(6*t+ph)*t+.071*t*t
    tX=x+L*t*ca-k*sa;tY=y+L*t*sa+k*ca
    W=wid*(.056+.944*sin(pi*t)**.84)*(.60+.40*sin(17*t+ph)**2)
    m=[]
    for q in (-1,-.51,0,.51,1):
     X=tX-sa*W*q;Y=tY+ca*W*q
     if not(113.38<X<117.26 and 13.28<Y<15.83):break
     z=oldtop(X,Y)
     if not z:break
     z=z[0][2]
     curl=.018*(abs(q)**1.4)*sin(16*t+ph)*sin(pi*t)
     rise=.022*sin(pi*t)+.006*sin(12*t+ph)**2
     at=z+.006+rise+curl
     if i==0:at=z-.010
     m.append((X,Y,z,at))
    if len(m)<5:break
    if pts and any(abs(u[2]-v[2])>.125 for u,v in zip(m,pts[-1])):break
    pts.append(m)
   if len(pts)==25:dr.append(pts)
  assert len(dr)==16,(j,len(dr))
  ret.append(dr)
 return ret
def build(data):
 c=bpy.data.collections.new(P+'East rock bench | stranded brown kelp');S.collection.children.link(c)
 C=[('Near-black olive stipe',(.156,.173,.077)),('Wet dark brown frond',(.206,.174,.078)),('Warm olive frond',(.306,.296,.124)),('Translucent amber rim',(.403,.317,.124)),('Burnt ochre bladders',(.381,.236,.089))]
 M=[]
 for n,color in C:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*color,1);m.use_nodes=True
  no=m.node_tree.nodes.get('Principled BSDF');no.inputs['Base Color'].default_value=(*color,1);no.inputs['Roughness'].default_value=.43
  no.inputs['Coat Weight'].default_value=.23;M.append(m)
 for j,dr in enumerate(data):
  V=[];F=[];mat=[]
  def face(f,m):F.append(tuple(f));mat.append(m)
  for k,rows in enumerate(dr):
   b=len(V);n=len(rows);w=len(rows[0]);half=n*w
   for side in (0,1):
    V.extend([(x,y,z-0.008*side) for rr in rows for x,y,bed,z in rr])
   for i in range(n-1):
    for q in range(w-1):
     a=b+i*w+q; quad=(a,a+w,a+w+1,a+1)
     mi=0 if i<3 else (3 if q in (0,3) and ((i+k)%9<3) else (2 if k%4 in (1,2) else 1))
     face(quad,mi);face([v+half for v in reversed(quad)],0)
   for i in range(n-1):
    for q in (0,w-1):
     a=b+i*w+q;face((a,a+half,a+w+half,a+w),0)
   for i in (0,n-1):
    for q in range(w-1):
     a=b+i*w+q;face((a,a+1,a+1+half,a+half),0)
   # Small bladder pairs gather just beside the midrib in every third blade.
   if k%3==0:
    for i,q in ((9,1),(11,3),(15,1),(17,3)):
     x,y,z,h=rows[i][q];base=len(V)
     for ring in (-1,-.53,.25,.82,1):
      rr=.022*sqrt(max(.009,1-ring*ring))
      for p in range(8):
       a=p*pi/4;V.append((x+.030/.022*rr*cos(a),y+rr*sin(a),h+.014 + ring*.026))
     face(range(base,base+8),0);face(range(base+32,base+40),4)
     for u in range(4):
      for p in range(8):
       q0=(p+1)%8;a=base+u*8
       face((a+p,a+q0,a+q0+8,a+p+8),4 if p%5 else 3)
  nm=P+('Inner','Middle','Outer')[j]+' | grounded fluted wrack fan'
  me=bpy.data.meshes.new(nm);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for f,p in zip(me.polygons,mat):f.material_index=p
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(nm,me);c.objects.link(ob)
def qa(data):
 obs=sorted([a for a in S.objects if a.name.startswith(P)],key=lambda a:a.name);assert len(obs)==3
 check=bvh(obs,R); count=0; clear=0
 for ob in obs:
  bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_contiguous and e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1e-4,ob.name;bm.free()
  for v in ob.data.vertices:
   x,y,z=v.co;assert 113.34<x<117.30 and 13.24<y<15.87 and .117<z<2.17,(x,y,z)
 for dr in data:
  for frond in dr:
   for i in (0,3,8,13,18,23):
    x,y,bed,h=frond[i][2]
    q=check((x,y,h+.23),(0,0,-1),.28)
    assert q and q[0][2]>=bed-.027,(x,y,bed,h,q)
    count+=1
 for j in range(89):
  x=112.84+j*.080
  for y in (12.93,13.15,15.98,16.26,16.83,17.75,18.41,19.51,20.72,21.58,22.37):
   assert not check((x,y,4.7),(0,0,-1),6.9);clear+=1
 return dict(stage='S476',stranded_kelp_drifts=3,fluted_fronds=sum(map(len,data)),seating_probes=count,clear_sea_and_cleft_probes=clear,old_mesh_digest=digest())
data=plan();d=digest()
if not verify:build(data);bpy.context.view_layer.update()
q=qa(data);assert d==q['old_mesh_digest']
if not verify:
 S['S476 Kelp strandline']='Three drifts of stranded ruffled kelp lie on the south S449 bench; floors of both pools, the seaward edge and the cleft remain unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
