"""S495 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S495 | '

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
from math import sin,cos,pi,exp,sqrt,tau
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((40.265,42.188),(58.10,59.75),(40.01,42.73))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('S392 | Recessed blue-grey field')],R)
A=bvh([o for o in old if o.name.startswith(('S392 | Blind bay stone arch','S392 | Seated ashlar pier','S392 | Stone backing toe'))],R)
fields=[(40.756,.342,40.485,41.964,.415),(41.7005,.324,40.485,41.964,.415)]
def profile(x,w,z0,s,r):
 return s+r*sqrt(max(0,1-(x/w)**2))
def arch(x,w,z0,s,r,N=38):
 return [(x-w+.022,z0),(x+w-.022,z0),(x+w,z0+.028)]+[(x+w*cos(pi*k/N),s+r*sin(pi*k/N)) for k in range(N+1)]+[(x-w,z0+.028)]
def build():
 C=bpy.data.collections.new(P+'Daybreak and moon tide | the lower turning bay');S.collection.children.link(C)
 M=[]
 for i,(n,col,rough,metal) in enumerate([
 ('Blackened marine bronze',(.215,.145,.074),.46,.67),('Picked brass edge',(.58,.386,.156),.43,.75),('Shell lime bed',(.25,.261,.211),.88,0),
 ('North dusk deep lapis',(.078,.184,.249),.36,0),('North dusk middle indigo',(.116,.254,.345),.38,0),('North dusk pale plum',(.232,.330,.434),.41,0),('North dusk upper blue',(.163,.295,.397),.39,0),
 ('Dawn violet glaze',(.352,.337,.431),.42,0),('Dawn young amber sky',(.696,.449,.282),.42,0),('Dawn rose shell scarlet',(.660,.359,.3),.4,0),('Dawn soft apricot',(.72,.516,.37),.4,0),
 ('Lagoon deep teal',(.103,.287,.311),.39,0),('Lagoon surf jade',(.237,.496,.472),.4,0),('Lagoon pale foam',(.534,.685,.605),.39,0),('Blue near-water plank',(.11,.223,.29),.39,0),
 ('Bone moon and shell star',(.809,.772,.568),.38,0),('Set gold morning sun',(.858,.674,.319),.39,0),('Low silver horizon',(.362,.515,.510),.39,0),
 ('Old gold flecks',(.705,.515,.212),.42,.58),('Glazed evening pale violet',(.327,.399,.495),.39,0),
 ('Dawn aqua reflection',(.282,.447,.452),.41,0),('Dawn copper water',(.534,.349,.254),.40,0)]):
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*col,1);m.use_nodes=True
  T=m.node_tree;s=T.nodes.get('Principled BSDF');s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough
  co=T.nodes.new('ShaderNodeTexCoord');no=T.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=87;no.inputs['Detail'].default_value=2.8
  q=T.nodes.new('ShaderNodeValToRGB')
  for e,k in zip(q.color_ramp.elements,(.82,1.13)):e.color=(*(v*k for v in col),1)
  bu=T.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.004;bu.inputs['Strength'].default_value=.20
  T.links.new(co.outputs['Object'],no.inputs['Vector']);T.links.new(no.outputs['Fac'],q.inputs[0]);T.links.new(q.outputs[0],s.inputs['Base Color']);T.links.new(no.outputs['Fac'],bu.inputs['Height']);T.links.new(bu.outputs[0],s.inputs['Normal']);M.append(m)
 def mesh(n,V,F,K):
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(P+n,me);C.objects.link(ob)
 def prism(n,pts,lo,hi,col,bevel=None):
  L=len(pts);V=[(x,y,z)for y in (lo,hi) for x,z in pts];F=[tuple(reversed(range(L))),tuple(range(L,L*2))]+[(k,(k+1)%L,(k+1)%L+L,k+L)for k in range(L)]
  mesh(n,V,F,[col,col]+[col if bevel is None else bevel]*L)
 def trim(n,path,r,yy,col):
  N=10;V=[];F=[]
  for i,(x,z) in enumerate(path):
   a,b=path[(i-1)%len(path)];c,d=path[(i+1)%len(path)];dx,dz=c-a,d-b;Q=sqrt(dx*dx+dz*dz)
   V.extend((x-dz/Q*r*cos(tau*k/N),yy-r*sin(tau*k/N),z+dx/Q*r*cos(tau*k/N)) for k in range(N))
  for i in range(len(path)):
   j=(i+1)%len(path)
   for k in range(N):l=(k+1)%N;F.append((i*N+k,i*N+l,j*N+l,j*N+k))
  mesh(n,V,F,[col]*len(F))
 for j,(x,w,z,s,q) in enumerate(fields):
  name=('Dawn','Moon tide')[j]
  prism(f'{name} | lime-bedded arch tablet',arch(x,w,z,s,q),59.658,59.694,2)
  trim(f'{name} | cast bronze outside arris',arch(x,w-.008,z+.010,s-.004,q-.005),.018,59.648,0)
  trim(f'{name} | chased brass lip',arch(x,w-.023,z+.024,s-.009,q-.015),.0085,59.635,1)
  a=w-.045;zl=z+.051;V=[];F=[];K=[];N=20;D=.035;rng=Random(119+j)
  def water(v):return 41.19+.069*sin(8*v+.65*j)+.055*sin(18*v-.31*j)+.048*exp(-((v-.10)/.098)**2)
  for l in range(53):
   Z=zl+(l+.5)*D
   if Z>42.355:break
   for n in range(N):
    dx=(n+(0.30 if l%2 else 0))*(2*a/N)+a/N-a
    if abs(dx)>.983*a or Z+.019>profile(dx,w-.040,z,s-.016,q-.033):continue
    Z1=Z+.0042*sin(dx*19+l*.7)
    m=rng.random()
    border=water(dx)
    y=59.651+rng.uniform(-.0032,.005)
    if Z1<border:
     dy=border-Z1
     k=(13 if dy<.034 else 11 if m<.40 else 12) if (dy%(.117+.022*sin(dx*13)))<.047 else (14 if m<.56 else 11)
     if j==0:
      if dy<.385 and abs(dx+.031-.039*sin(l*1.67))<(.20-dy*.34) and m>.50:k=21 if dy>.13 else 16
      elif m>.81:k=20
     elif dy<.32 and abs(dx-.052)<(.13-dy*.26) and m>.67:k=17
    else:
     t=max(0,min(1,(Z1-border)/1.02))
     if j==0:k=(8 if m<.48 else 10) if t<.37 else ((9 if m<.52 else 10) if t<.72 else (7 if m<.73 else 9))
     else:k=(5 if m>.48 else 4) if t<.41 else (6 if m>.21 else 19) if t<.76 else (3 if m>.35 else 4)
     c=(dx+(.026 if j==0 else -.071),Z1-(41.65 if j==0 else 41.81))
     if abs(c[0])>.25 or abs(c[1])>.25:pass
     elif j==0 and c[0]**2+c[1]**2 < .119**2:k=16
     elif j==1 and c[0]**2+c[1]**2<.115**2 and (c[0]+.044)**2+(c[1]-.025)**2 > .092**2:k=15
     elif j==1 and any((dx-xc)**2+(Z1-zc)**2<.019**2 for xc,zc in [(-.19,41.65),(.17,42.13),(.221,41.71),(-.105,42.11),(-.19,41.91)]):k=18
    w1=a/N-.0022;h1=(D-.0047)/2
    pts=[(dx-w1+.003,Z1-h1),(dx+w1-.003,Z1-h1),(dx+w1,Z1-h1+.003),(dx+w1,Z1+h1-.003),(dx+w1-.003,Z1+h1),(dx-w1+.003,Z1+h1),(dx-w1,Z1+h1-.003),(dx-w1,Z1-h1+.003)]
    a0=len(V);V.extend((x+X,f,z0)for f in (y,y+.010) for X,z0 in pts)
    F.extend((tuple(a0+i for i in reversed(range(8))),tuple(a0+8+i for i in range(8))));K.extend((k,k))
    for b in range(8):
     c=(b+1)%8;F.append((a0+b,a0+c,a0+8+c,a0+8+b));K.append(2 if rng.random()<.27 else k)
  mesh(f'{name} | hand-set arched enamel tesserae',V,F,K)
  for l,(u,k) in enumerate(((-w+.055,z+.078),(w-.055,z+.078),(-w+.049,s-.009),(w-.049,s-.009))):
   PTS=[(x+u+.017*cos(tau*i/16),k+.017*sin(tau*i/16))for i in range(16)]
   prism(f'{name} | brass fixing rosette {l+1}',PTS,59.624,59.661,18,1)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==16,len(obs)
 H=bvh(obs,R);seat=clear=0
 for j,(x,w,z,s,r) in enumerate(fields):
  for i in range(15):
   u=-.93*w+1.86*w*i/14
   for l in range(27):
    k=z+.05+(profile(u,w,z,s,r)-z-.10)*l/26
    q=H((x+u,59.596,k),(0,1,0),.13);a=G((x+u,59.595,k),(0,1,0),.142);b=A((x+u,59.595,k),(0,1,0),.145)
    assert q and a and a[0][1]>q[0][1]+.012,(j,u,k,q,a)
    assert not b or b[0][1]>q[0][1]+.007,(j,u,k,q,b)
    seat+=1
 for i in range(31):
  for j in range(18):
   x=40.28+.062*i;z=40.035+.145*j
   assert not H((x,59.1,z),(0,1,0),.492);clear+=1
 faces=0;miny=100.0
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1e-7 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  faces+=len(bm.faces);bm.free()
  for v in o.data.vertices:
   x,y,z=v.co;miny=min(y,miny)
   assert 40.40<x<42.05 and 59.614<y<59.702 and 40.45<z<42.41,(o.name,x,y,z)
 return dict(stage='S495',matched_blind_bay_tablets=2,closed_mesh_batches=len(obs),masonry_bearing_probes=seat,clear_original_landing_probes=clear,mosaic_mesh_faces=faces,nearest_landing_y=round(miny,5),old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S495 Daybreak and moon-tide cloisonne landing tablets']='Two enamel mosaic reliefs in the original blind bays below the tower stair, rendered with dawn light and night water motifs. Existing walls and approaches stay in place.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
