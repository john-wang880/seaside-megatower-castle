"""S503 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S503 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]); verify='verify' in sys.argv
R=((-60,-55.8),(-65.32,-61.84),(12.6,16.5))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
A=bvh([o for o in old if o.name.startswith('S111 |') and 'deck' in o.name],R)
def ground(x,y):
 h=G((x,y,15.9),(0,0,-1),3.3);assert h,(x,y);return h[0][2]
# The two runs leave the old 1 m stone approach on the west, and end short of the north cistern.
D=[('South',1.95,((.40,.62),(1.20,1.42))),('East',2.30,((.81,1.03),(1.70,1.92)))]
def xy(k,s,t):
 if k==0:return (-58.502+s,-64.52-t)
 return (-56.52+t,-64.52+s)
def zbed(k,s):return ground(*xy(k,s,.056))
def top(k,s):return 14.360+.005*sin(9*s+1.4*k)
def breakz(k,s):return zbed(k,s)+.51*(top(k,s)-zbed(k,s))
def build():
 C=bpy.data.collections.new(P+'Harvest sorting shelter | drained stone plinth');S.collection.children.link(C);M=[]
 for n,c,r in [('Slate rubble foundation',(.279,.275,.235),.91),('Sand-lime setting bed',(.462,.418,.331),.86),('Honey-grey shell limestone',(.535,.492,.400),.88),('Salt-worn bone limestone',(.586,.542,.445),.86),('Cool grey limestone',(.443,.448,.396),.91),('Dressed tawny sill strip',(.564,.477,.350),.77)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r;M.append(m)
 def make(n,V,F,K):
  n=P+n;m=bpy.data.meshes.new(n);m.from_pydata(V,[],F)
  for a in M:m.materials.append(a)
  for f,k in zip(m.polygons,K):f.material_index=k
  b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free();o=bpy.data.objects.new(n,m);C.objects.link(o)
 def st(k,l,r,a,b,lo,hi,V,F,K,m,bevel=.019):
  # Cross-sections of solid bevelled ashlar follow the near face with slight joint variations.
  width=r-l;depth=b-a;bevel=min(bevel,width*.22,depth*.22)
  shape=[(l+bevel,a),(r-bevel*.74,a),(r,a+bevel),(r,b-bevel),(r-bevel,b),(l+bevel*.8,b),(l,b-bevel),(l,a+bevel)]
  n=len(V)
  for i,t in enumerate((0,.124,.871,1)):
   for j,(s,d) in enumerate(shape):
    f=.88 if i in (0,3) else 1
    X,Y=xy(k,(l+r)/2+f*(s-(l+r)/2),(a+b)/2+f*(d-(a+b)/2))
    h0,h1=lo(s),hi(s);z=h0+(h1-h0)*t
    V.append((X,Y,z))
  F.append(tuple(n+j for j in range(8)));K.append(m)
  for i in range(3):
   for j in range(8):
    q=n+8*i+j;v=n+8*i+(j+1)%8;F.append((q,v,v+8,q+8));K.append(m if i==1 else min(m+1,5))
  F.append(tuple(n+24+j for j in range(8)));K.append(m)
 def covered(L,holes):
  a=0;O=[]
  for l,r in holes:O.append((a,l));a=r
  O.append((a,L));return O
 for k,(name,L,holes) in enumerate(D):
  V,F,K=[],[],[];rng=Random(50311+k)
  V0,F0,K0=[],[],[]
  for l,r in covered(L,holes):
   st(k,l,r,-.014,.112,lambda s:zbed(k,s)-.13,lambda s:breakz(k,s)+.022,V0,F0,K0,1,.012)
   n=max(2,round((r-l)/.264));ends=[l]+[l+(r-l)*i/n+rng.uniform(-.023,.023) for i in range(1,n)]+[r]
   for a,b in zip(ends,ends[1:]):
    st(k,a+.007,b-.007,-.005,.153+rng.uniform(-.007,.017),lambda s:zbed(k,s)-.072,lambda s:breakz(k,s)-.008,V,F,K,rng.choice([2,2,3,4]))
  # A continuous deeper upper backing spans each vent without closing the bottom channel.
  st(k,0,L,-.031,.104,lambda s:breakz(k,s)-.014,lambda s:top(k,s)+.011,V0,F0,K0,1,.009)
  make(name+' fitted limestone bedding',V0,F0,K0)
  n=8 if k==0 else 9
  ends=[0]+[L*i/n+rng.uniform(-.037,.037) for i in range(1,n)]+[L]
  for a,b in zip(ends,ends[1:]):
   st(k,a+.006,b-.006,-.025,.142+rng.uniform(-.007,.013),lambda s:breakz(k,s)+.003,lambda s:top(k,s)-.013,V,F,K,rng.choice([2,2,3,4]))
  make(name+' jointed ashlar courses',V,F,K)
  V,F,K=[],[],[]
  for i in range(4 if k==0 else 5):
   n=4 if k==0 else 5;l=L*i/n;r=L*(i+1)/n
   st(k,l+.005,r-.005,-.062,.187,lambda s:top(k,s)-.033,lambda s:14.413+.004*sin(12*s),V,F,K,5)
  make(name+' drip-shouldered capstones',V,F,K)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==6
 for o in obs:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  for v in o.data.vertices:
   x,y,z=v.co;assert -58.505<x<-56.30 and -64.72<y<-62.19 and 13.22<z<14.423,(o.name,tuple(v.co))
 H=bvh(obs,R)
 bearing=cap=vents=paths=0
 for k,(_,L,holes) in enumerate(D):
  for j in range(1,99):
   s=L*j/100
   x,y=xy(k,s,.061);g=ground(x,y)
   q=H((x,y,14.45),(0,0,-1),.115)
   assert q and 14.343<q[0][2]<14.424,(k,s,q)
   a=A((*xy(k,s,-.026),14.51),(0,0,-1),.18)
   assert a and abs(a[0][2]-14.45)<.015,(k,s,a);cap+=1
   if not any(l-.01<s<r+.01 for l,r in holes):
    q=H((x,y,g-.16),(0,0,1),.175)
    assert q and q[0][2]<g+.005,(k,s,q,g);bearing+=1
  for l,r in holes:
   for j in range(13):
    s=l+.042+(r-l-.084)*j/12
    for w in (.22,.34,.46,.60,.72):
     x,y=xy(k,s,.20);z=zbed(k,s)+w*(breakz(k,s)-zbed(k,s))
     h=H((x,y,z),((0,1,0) if k==0 else (-1,0,0)),.19)
     assert not h,(k,s,w,h);vents+=1
 for i in range(24):
  for j in range(56):
   x=-59.49+i*.0405;y=-65.18+j*.059
   assert not H((x,y,16.3),(0,0,-1),3.6),(x,y);paths+=1
 # Adjacent garden circulation remains outside the modeled perimeter.
 for i in range(42):
  for j in range(14):
   x=-59.49+i*.086;y=-65.21+j*.027
   assert not H((x,y,16.3),(0,0,-1),3.6),(x,y);paths+=1
 return dict(stage='S503',stone_assemblies=len(obs),vent_and_drain_openings=4,terrain_bearing_probes=bearing,cap_deck_separation_probes=cap,clear_vent_probes=vents,clear_routes_probes=paths,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S503 Harvest shelter plinth']='Fitted south and east limestone courses below the old sorting deck; four open low gaps in the plinth for drainage and ventilation. Original ramp, roof and cistern unchanged.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
