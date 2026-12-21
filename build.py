"""S539 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S539 | '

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
from random import Random
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
TX=-.84; TY=-.62
R=((-162,-149.5),(164.6,171.34),(8.5,29.8))
old=[o for o in S.objects if not o.name.startswith(P)]
terrain=('V002 | western headland',)
G=bvh([o for o in old if o.name.startswith(terrain)],R)
E=bvh([o for o in old if not o.name.startswith(terrain+('Open sea |','Broken coastal surf','V010 | headland','Distant ocean'))],R)
def cast(B,p,d,l):return B((p[0]+TX,p[1]+TY,p[2]),d,l)
def g(x,y):
 q=cast(G,(x,y,29.7),(0,0,-1),21.1)
 assert q,(x,y);return q[0][2]
X=-154.45
Y=(166.28,166.73,167.25,167.95,168.48,169.12,169.68,170.01)
def build():
 C=bpy.data.collections.new(P+'Broken folded crown and open shelter on the northern bluff');S.collection.children.link(C)
 M=[]
 for n,c in [('shadowed blue slate',(.177,.230,.250)),('bedded grey slate',(.276,.319,.327)),('worn olive-gray shale',(.334,.362,.313)),('dark fold crease',(.126,.170,.176)),('calcite fracture threads',(.633,.596,.491)),('oxidized iron clay',(.424,.312,.236)),('moss in lee',(.270,.330,.200)),('slate and quartz blade',(.459,.481,.454)),('pale moss tips',(.364,.407,.264))]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.89
  M.append(m)
 def mesh(n,V,F,K):
  name=P+n;d=bpy.data.meshes.new(name);d.from_pydata([(x+TX,y+TY,z) for x,y,z in V],[],F);d.update()
  for m in M:d.materials.append(m)
  for f,k in zip(d.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  o=bpy.data.objects.new(name,d);C.objects.link(o)
 def rows(n,verts,color):
  N=len(verts[0]);L=len(verts);V=[p for row in verts for p in row];F=[];K=[]
  for i in range(L-1):
   for j in range(N):
    k=(j+1)%N;F.append((i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j));K.append(color(i,j))
  F.extend((tuple(reversed(range(N))),tuple(range((L-1)*N,L*N))));K.extend((1,1))
  mesh(n,V,F,K)
 # Two continuous bearing walls. Cross sections taper and shift against the old sediment.
 for s,l in ((-1,'west'),(1,'east')):
  V=[]
  for js in range((len(Y)-1)*5+1):
   k0=min(len(Y)-2,js//5);f=js/5-k0;j=k0+f
   y=Y[k0]*(1-f)+Y[k0+1]*f
   def mix(vals):return vals[k0]*(1-f)+vals[k0+1]*f
   Cx=X+s*(1.87+.36*cos(j*pi/9))+.11*sin(j*.95+.64*s)
   w=mix((.62,.90,1.09,1.20,1.08,.95,.74,.28))*(.81 if s>0 else 1.02)
   H=mix((.51,.88,1.12,1.48,1.93,2.17,1.34,.40))*(1 if s>0 else 1.03)
   pts=((-1.02,-.22),(-1.15,.09),(-.76,.42),(-.47,.73),(.02,1.01),(.46,.88),(.71,.51),(1.05,.15),(.93,-.24))
   a=[]
   for k,(f,t) in enumerate(pts):
    x=Cx+w*f;yy=y+.091*sin(k*.7+j*.95+s)*sin(j*pi/7);z=g(x,yy)+(H*t if t>0 else -.62+H*t)+.068*sin(k*1.31+j*.97)*(t>.15)
    a.append((x,yy,z))
   V.append(a)
  rows(l+' buried folded bearing tongue',V,lambda i,j:4 if j in (3,5) and (i+(s>0))%5==2 else 5 if j==2 and i in (3,5) else [1,0,1,2,7,1,3,0,3][j])
 # Offset broad crown and slimmer upper fracture sheet, leaving the low eye underneath.
 for top in (False,True):
  V=[]
  for j,y in enumerate((167.72,168.02,168.37,168.70,169.12,169.52,169.69)):
   if top:y+=.036*sin(j+.44)
   w=(1.52,1.91,2.06,2.20,2.33,2.13,1.72)[j]*(.84 if top else 1.0)
   cx=X+.12*sin(j*1.57)-(.21 if top else .0);a=[]
   for k,(f,u) in enumerate(((-1,.14),(-.79,.03),(-.33,-.08),(.30,-.13),(.81,.01),(1,.28),(.73,.76),(.20,.96),(-.28,.94),(-.70,.78),(-.96,.55))):
    x=cx+w*f; yy=y+.074*cos(.73*k+.42*j)
    h=1.23+.091*sin(j*.67+k*.39)
    if abs(f)>.68:h-=.25*(abs(f)-.68)/.32
    H=(.55+.16*sin(j*.41+.42)) if not top else (.40+.09*cos(j*.65))
    # Protection is measured against the actual terrain below the roof, not an assumed plane.
    z=g(x,yy)+h+u*H+(.58 if top else 0)
    a.append((x,yy,z))
   V.append(a)
  rows('Fractured thin upper slate plate' if top else 'Overhanging north-facing slate lintel',V,lambda i,j:4 if j in (6,8) and i in (1,2,5) else 5 if j in (5,10) and i%3==1 else [0,0,3,1,0,1,7,2,2,1,1][j])
 # Small wedge fragments stop well outside the central sightline.
 for j,(x,y,w,l,h) in enumerate(((-157.78,168.36,.62,.78,.45),(-158.21,169.44,.54,.69,.35),(-157.46,169.80,.49,.50,.32),(-151.37,168.81,.63,.68,.47),(-151.36,169.93,.52,.47,.43),(-152.30,170.30,.49,.40,.35),(-158.20,167.32,.46,.67,.29),(-150.83,167.93,.51,.60,.40))):
  # Compact shards follow one terrain panel; never span a cliff-face height jump.
  done=False
  for dy in (0,-.22,-.44,-.66,-.88,-1.10):
   for k in (1,.85,.70,.57,.46,.34,.25):
    z=[g(x+px*w*k,y+dy+py*l*k) for px,py in [(0,0),(1.1,0),(-1.1,0),(0,1.1),(0,-1.1),(.8,.8),(-.8,.8),(.8,-.8),(-.8,-.8)]]
    if max(z)-min(z)<.75:
     w*=k;l*=k;y+=dy;done=True;break
   if done:break
  assert done,(j,x,y)
  V=[];rng=Random(539+j);N=7
  zz=[(cos(k*2*pi/N)*rng.uniform(.82,1.11),sin(k*2*pi/N)*rng.uniform(.82,1.11)) for k in range(N)]
  for z,L in ((-.16,.91),(.063,1.0),(h,.62)):
   a=[]
   for k,(u,v) in enumerate(zz):
    DX=x+u*w*L-.04*(z>.1);D=y+v*l*L
    a.append((DX,D,g(DX,D)+z+(h*.21*sin(k+j) if z>.1 else 0)))
   V.append(a)
  rows(f'Embedded angular shoulder fragment {j+1:02d}',V,lambda i,k:(4 if k==j%N else (2 if i else 1)))
def qa():
 obs=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name);assert len(obs)==12,len(obs)
 for o in obs:
  if 'shoulder fragment' in o.name:
   zs=[v.co.z for v in o.data.vertices];assert max(zs)-min(zs)<1.43,(o.name,min(zs),max(zs))
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>.003 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
 def tri(o):
  d=o.data;d.calc_loop_triangles()
  return BVHTree.FromPolygons([v.co for v in d.vertices],[tuple(t.vertices) for t in d.loop_triangles],all_triangles=True)
 crown=tri(next(o for o in obs if 'lintel' in o.name))
 for o in obs:
  if 'bearing tongue' in o.name or 'upper fracture plate' in o.name:
   assert crown.overlap(tri(o)),('No seated crown joint',o.name)
 N=bvh(obs,R);B=bvh([o for o in obs if 'bearing tongue' in o.name],R);eye=0;clear=0;bearing=0;legacy=0;minimum=5
 for j in range(13):
  y=168.04+.109*j
  for i in range(13):
   x=X-.59+i*.098;z=g(x,y);a=cast(N,(x,y,z+.077),(0,0,1),2.8)
   assert a and 'lintel' in a[1] and a[0][2]-z>.86,(x,y,z,a)
   minimum=min(minimum,a[0][2]-z);eye+=1
 for s in (-1,1):
  for j in range(21):
   y=166.75+j*.137; seen=0
   for d in (1.34,1.47,1.60,1.73,1.86,1.99,2.12,2.25,2.38,2.51,2.64,2.77):
    x=X+s*d;z=g(x,y);a=cast(B,(x,y,z-2.20),(0,0,1),2.12)
    if a and 'bearing tongue' in a[1]:seen+=1;bearing+=1
   assert seen>=2,(s,y,seen)
 for y in (165.44,165.61,165.81,170.96,171.11):
  for i in range(55):
   x=-159.2+.165*i
   assert not cast(N,(x,y,29.65),(0,0,-1),21.13),(x,y);clear+=1
 for j in range(26):
  y=166.11+j*.169
  for i in range(33):
   x=-158.76+i*.260;q=cast(G,(x,y,29.7),(0,0,-1),21.1);z=q[0][2] if q else 8.5
   alt=min(29.7,z+3.1) if q else 29.7
   old=cast(E,(x,y,alt),(0,0,-1),alt-z+.08)
   assert not old,(x,y,old);legacy+=1
 return dict(stage='S539',closed_mesh_parts=len(obs),seated_crown_contacts=3,bearing_tongue_probes=bearing,roof_over_open_eye_probes=eye,min_sampled_eye_height_m=round(minimum,4),unchanged_outside_strips=clear,prior_feature_exclusion_probes=legacy,old_mesh_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==h
if not verify:
 S['S539 Northern bluff folded rock shelter']='Two buried slate supports carry a low cracked crown west of the lee shore spur, retaining terrain below and leaving an open eye. This is static scenery.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
