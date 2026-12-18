"""S468 east tidal cleft tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S468 | '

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
from random import Random
from math import sin,cos,tau
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((94,116),(19,30),(-3,30))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith(('S363 |','V008 |','V010 |','S449 |'))],R)
def ground(x,y):
 q=G((x,y,29),(0,0,-1),31.8)
 return q[0][2] if q else None
def material(n,a):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*a,1);m.use_nodes=True
 f=m.node_tree;shader=f.nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.9
 noise=f.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=12;noise.inputs['Detail'].default_value=4
 tex=f.nodes.new('ShaderNodeTexCoord');f.links.new(tex.outputs['Object'],noise.inputs['Vector'])
 ramp=f.nodes.new('ShaderNodeValToRGB')
 for e,k,t in zip(ramp.color_ramp.elements,(.73,1.18),(.15,.87)):
  e.position=t;e.color=(*(c*k for c in a),1)
 f.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);f.links.new(ramp.outputs[0],shader.inputs['Base Color'])
 b=f.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.14;b.inputs['Distance'].default_value=.03
 f.links.new(noise.outputs['Fac'],b.inputs['Height']);f.links.new(b.outputs['Normal'],shader.inputs['Normal'])
 return m
def slab(n,seed,x,y,l,w,h,ang,k=0,main=False):
 rng=Random(seed);N=12 if main else 7
 Q=[]
 for i in range(N):
  a=tau*(i+rng.uniform(-.22,.22))/N
  s=rng.uniform(.84,1.11);u=l*cos(a)*s;v=w*sin(a)*s
  Q.append((u,v,rng.uniform(-.075,.085)))
 L=((.89,-.31),(1,.14),(.94,.25),(.98,.42),(.85,.77),(.74,1.0))
 pts=[];z=[]
 for j,(rho,t) in enumerate(L):
  for u,v,jitter in Q:
   aa=rho*u+(t-.3)*.13*l;bb=rho*v+t*.20*w
   xx=x+aa*cos(ang)-bb*sin(ang);yy=y+aa*sin(ang)+bb*cos(ang)
   gg=ground(xx,yy)
   if not (96<xx<107 and (20.9<yy<22.53 or 26.55<yy<28.08)) or gg is None or not (.42<gg<4.72):return
   z.append(gg);pts.append((xx,yy,gg+(t+jitter)*h))
 if max(z)-min(z)>max(.15,h*1.38):
  return
 cz=ground(x,y)
 if cz is None or not (.42<cz<4.72) or abs(cz-sum(z)/len(z))>max(.34,h*.68):return
 bot=len(pts);pts.append((x,y,cz-h*.30))
 F=[(bot,(i+1)%N,i) for i in range(N)];I=[0]*N
 for j in range(len(L)-1):
  for i in range(N):
   F.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
   I.append((0,1,2,3,4)[j] if (i+k)%5 else (1,2,2,4,3)[j])
 for i in range(N): 
  if i==0:pts.append((x+.07*l,y+.06*w,ground(x+.07*l,y+.06*w)+h*1.06))
  F.append(((len(L)-1)*N+i,(len(L)-1)*N+(i+1)%N,len(pts)-1));I.append(4 if (i+k)%5 else 3)
 m=bpy.data.meshes.new(P+n);m.from_pydata(pts,[],F)
 for a in M:m.materials.append(a)
 for p,i in zip(m.polygons,I):p.material_index=i
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
 okay=all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-6
 if not okay:
  b.free();bpy.data.meshes.remove(m);return
 b.to_mesh(m);b.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o);o['bearing_center']=[x,y];o['reference_size']=[l,w,h];return o
groups=(
 ('South',((100.80,22.15,.62,.24,.32,.09),(102.18,22.15,.81,.30,.47,-.08),(103.65,22.14,.76,.28,.40,.15))),
 ('North',((100.20,27.11,.73,.26,.28,.07),(102.47,27.13,1.02,.28,.48,.18),(104.31,27.22,.93,.38,.39,-.09))))
def build():
 global C,M
 C=bpy.data.collections.new(P+'East cleft | split stonefall on two existing banks');S.collection.children.link(C)
 M=[material('Damp shale foot',(.154,.163,.151)),material('Cold blue cleavage',(.214,.245,.249)),material('Honey-brown split band',(.352,.253,.157)),material('Older rusted face',(.287,.251,.199)),material('Pale weathered crown',(.348,.345,.288))]
 for i,(name,large) in enumerate(groups):
  rng=Random(468170+i)
  served=[]
  for j,(x,y,l,w,h,a) in enumerate(large):
   for f,dx,dy in sorted(((f,dx,dy) for f in (1,.92,.84,.76) for dx in (0,.20,-.20,.40,-.40,.64,-.64) for dy in (0,.10,-.10,.20,-.20,.29,-.29)),key=lambda p:2.8*(1-p[0])+abs(p[1])+abs(p[2])):
    X,Y=x+dx,y+dy
    if any(((u-X)/(.87*(r+l*f)))**2+((v-Y)/(.91*(d+w*f)))**2<1 for u,v,r,d in served):continue
    if slab('%s stonefall main slab %02d'%(name,j+1),970+i*30+j,X,Y,l*f,w*f,h*f,a,k=j,main=True):
     served.append((X,Y,l*f,w*f));break
   else:raise RuntimeError(('No sufficiently clear bearing for main slab',name,j,x,y))
  large=served
  dots=[]
  for j in range(460):
   p=rng.choice(large);xx=p[0]+rng.uniform(-1.27,1.26);yy=p[1]+rng.uniform(-.43,.52)
   if any(((q[0]-xx)/(q[2]*.90))**2+((q[1]-yy)/(q[3]*.92))**2<1 for q in large):continue
   r=rng.uniform(.061,.19);w=r*rng.uniform(.40,.75)
   if any((x-xx)**2+(y-yy)**2<(r*.76+h*.77)**2 for x,y,h in dots):continue
   gg=ground(xx,yy)
   if gg is None:continue
   obj=slab('%s splinter %03d'%(name,len(dots)+1),7000+i*500+j,xx,yy,r,w,r*rng.uniform(.40,.74),rng.uniform(-.55,.55),j)
   if obj:dots.append((xx,yy,r))
   if len(dots)==27:break
def qa():
 obj=[o for o in S.objects if o.name.startswith(P)]
 assert len(obj)>=50 and sum('main slab' in o.name for o in obj)==6,len(obj)
 g=bvh(obj,R);bear=0
 for o in obj:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-6,o.name;b.free()
  x,y=o['bearing_center'];z=ground(x,y);q=bvh([o],R)((x,y,z-.26),(0,0,1),.30)
  assert q and q[0][2]<z+.028,(o.name,q,z);bear+=1
  for v in o.data.vertices:
   a,b,c=v.co
   assert 96<a<107 and (20.9<b<22.53 or 26.55<b<28.08) and c>=.3,(o.name,tuple(v.co))
 preserve=0
 for i in range(113):
  x=95+i*.2
  for j in range(32):
   y=22.6+j*.125
   assert not g((x,y,10),(0,0,-1),13),(x,y);preserve+=1
 pool=bvh([o for o in old if o.name.startswith('S250 |') and 'retained water' in o.name],((106,113),(15,19),(2,4)))
 untouched=0
 for i in range(54):
  for j in range(27):
   x,y=107+i*.1,15.92+j*.102
   if pool((x,y,6),(0,0,-1),4):
    assert not g((x,y,10),(0,0,-1),13)
    untouched+=1
 assert untouched>500
 return dict(stage='S468',main_fractured_slabs=6,compact_halo_splinters=len(obj)-6,closed_meshes=len(obj),ledge_bearings=bear,unchanged_open_cleft_probes=preserve,retained_tidepool_probes=untouched,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S468 East cleft stonefall']='Two irregular landward stonefall tongues follow the older S363 bedding, preserving the open tidal separation and S250 pools.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
