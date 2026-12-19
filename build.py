"""S492 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S492 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((100,128),(45.4,63),(-4,10.7))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V008 | coastal rock')],R)
K=bvh([o for o in old if o.name.startswith(('S384 |','V007 |','S89 |'))],R)
seats=[
 ('Outer island, leaning quartz crown',118.83,48.35,2.30,1.16,.055,1.64,.28),
 ('Outer island, northern split',116.71,50.56,1.83,.67,.13,.72,.70),
 ('Outer island, broken eastern toe',121.18,47.91,.66,.57,-.29,.53,1.0),
 ('Northern shoal, fractured slate back',103.92,57.81,1.77,1.09,.22,1.26,1.63),
 ('Northern shoal, west cleave',102.02,58.09,.62,.61,-.26,.56,2.10),
 ('Northern shoal, wave-side spur',104.42,59.30,1.14,.57,-.20,.64,2.46),
 ('Detached skerry, three-faced crown',110.04,59.93,.65,1.27,.01,.74,3.68)]
sections=[(-.42,.78),(.06,1),(.31,.95),(.37,.94),(.43,.88),(.64,.83),(.67,.77),(.87,.75),(.985,.62),(1.02,.31)]
def zground(x,y):
 h=G((x,y,9.6),(0,0,-1),12);return h[0][2] if h else None
def offset(t,rx,ry,rot,s):
 u=cos(t)*rx*s;v=sin(t)*ry*s
 return cos(rot)*u-sin(rot)*v,sin(rot)*u+cos(rot)*v
def build():
 C=bpy.data.collections.new(P+'Northeast skerries | split quartz and slate');S.collection.children.link(C)
 M=[]
 for i,(n,rgb,rgh) in enumerate([
 ('Cool, salt-wet slate',(.149,.203,.215),.81),
 ('Fresh blue-grey fracture',(.222,.266,.286),.90),
 ('Weathered olive-grey crust',(.277,.306,.267),.92),
 ('Thin ivory quartz vein',(.478,.471,.419),.87),
 ('Warm sand in the seam',(.334,.287,.209),.91),
 ('Shadowed notch',(.129,.182,.193),.88),
 ('Pale upper stone',(.349,.381,.375),.89)]):
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
  T=m.node_tree;bs=T.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rgh
  co=T.nodes.new('ShaderNodeTexCoord');no=T.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=17;no.inputs['Detail'].default_value=3.1
  cr=T.nodes.new('ShaderNodeValToRGB')
  for e,s in zip(cr.color_ramp.elements,(.73,1.19)):e.color=(*(c*s for c in rgb),1)
  b=T.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.038
  T.links.new(co.outputs['Object'],no.inputs['Vector']);T.links.new(no.outputs['Fac'],cr.inputs['Fac']);T.links.new(cr.outputs[0],bs.inputs['Base Color']);T.links.new(no.outputs['Fac'],b.inputs['Height']);T.links.new(b.outputs[0],bs.inputs['Normal']);M.append(m)
 for j,(n,x,y,rx,ry,a,h,phase) in enumerate(seats):
  Q=24;r=Random(9381+j);V=[];F=[];Kidx=[]
  g0=zground(x,y);assert g0 and g0>.8,n
  az=[2*pi*(k+.15*sin(1.33*k+phase))/Q for k in range(Q)]
  radii=[.79+.16*cos(3*t+phase)+.081*cos(5*t-phase)+r.uniform(.02,.12) for t in az]
  for factor in (1.,.92,.84,.76,.66,.55,.46):
   z0=[]
   for k,t in enumerate(az):
    u,v=offset(t,rx*factor,ry*factor,a,radii[k]);z0.append(zground(x+u,y+v))
   if not all(g is not None and g>.08 for g in z0):continue
   def placed(i,k):
    lev,s=sections[i];u,v=offset(az[k],rx*factor,ry*factor,a,radii[k]*s);l=max(0.,lev)*rx*factor*.16
    return x+u+l,y+v+.12*l
   if all((g:=zground(*placed(i,k))) is not None and g>0 for i in range(len(sections)) for k in range(Q)):break
  else:raise RuntimeError(f'No continuous seat for {n}')
  rx*=factor;ry*=factor
  for i,(lev,s) in enumerate(sections):
   for k,t in enumerate(az):
    u,v=offset(t,rx,ry,a,radii[k]*s)
    lean=max(0.,lev)*rx*.16
    X,Y=x+u+lean,y+v+.12*lean
    g=zground(X,Y);assert g is not None and g>0,(n,i,k,X,Y,g)
    tip=.12*cos(t+phase)+.105*sin(3*t+1.2*phase)+.033*cos(8*t)
    if i==0:Z=g-.45
    else:
     dip=.112*cos(t-.42+j*.21)+.062*cos(2*t+phase)+.055*sin(5*t+phase)
     vein=(dip if i in (2,3,4) else -.64*dip if i in (5,6) else .22*dip)*min(1.,lev+.22)
     Z=max(g-.22,g0*.32+z0[k]*.68)+h*(lev+min(1.,lev+.09)*tip+vein)
    V.append((X,Y,Z))
  for i in range(len(sections)-1):
   for k,t in enumerate(az):
    l=(k+1)%Q;F.append((i*Q+k,i*Q+l,(i+1)*Q+l,(i+1)*Q+k))
    if i==2:m=3 if cos(t+phase*.8)+.37*sin(3*t+phase)>-.37 else (4 if k%3==0 else 1)
    elif i==5:m=3 if sin(t+phase*1.1)+.34*cos(4*t+phase)>.22 else (5 if cos(t*2+phase)>.25 else 1)
    elif i in (3,6):m=5 if sin(2*t+phase)>.28 else 1
    elif i<2:m=0 if sin(4*t+phase)>.25 else 1
    else:m=(6 if sin(3*t+phase)>.30 else 2) if i>=7 else (1 if k%5 else 4)
    Kidx.append(m)
  F.append(tuple(reversed(range(Q))));Kidx.append(0)
  F.append(tuple(range((len(sections)-1)*Q,len(sections)*Q)));Kidx.append(6 if j%2==0 else 2)
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F)
  for m in M:me.materials.append(m)
  for p,m in zip(me.polygons,Kidx):p.material_index=m
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(P+n,me);C.objects.link(ob)
def qa():
 obs=[bpy.data.objects[P+s[0]] for s in seats];H=bvh(obs,R)
 anchors=land=clear=0;peaks=[]
 for j,o in enumerate(obs):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_contiguous and e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.10,o.name;bm.free()
  for i,v in enumerate(o.data.vertices):
   x,y,z=v.co;g=zground(x,y)
   assert g is not None and g>0 and z>-1,(o.name,i,x,y,z,g)
   q=K((x,y,10),(0,0,-1),10)
   assert not q or z>q[0][2]+.08,(o.name,i,z,q)
   land+=1
   if i<24:
    assert .38<g-z<.52,(o.name,i,g,z)
    anchors+=1
  x,y=seats[j][1:3];h=bvh([o],R)((x,y,9.5),(0,0,-1),10);assert h and h[0][2]>zground(x,y)+.23
  peaks.append(round(h[0][2]-zground(x,y),3))
 for a,b,c,d in ((111.85,113.55,47.6,52.25),(106.2,108.65,57.3,61.25),(105.15,109.85,45.6,53.9),(121.2,126.3,53.3,55.2)):
  for i in range(17):
   for k in range(11):
    assert not H((a+(b-a)*i/16,c+(d-c)*k/10,9.5),(0,0,-1),12);clear+=1
 return dict(stage='S492',rooted_skerry_forms=len(obs),ground_footprint_probes=land,embedded_base_probes=anchors,open_gully_and_cleft_probes=clear,raised_crown_relief_m=peaks,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S492 Northeast quartz-skerry crowns']='Three northeastern skerries with broken quartz bands and rooted slate crowns; original reef, cleft, surf, and open sea preserved.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
