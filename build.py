"""S470 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S470 | '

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
from math import sin,cos,pi,tau,exp
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((-183,-161),(-64,-56),(14,24))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('V002 | western headland')],R)
C=None;M=[]
def ground(x,y):
 h=G((x,y,22),(0,0,-1),9)
 assert h,(x,y)
 return h[0][2]
def mat(n,c):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
 f=m.node_tree;bs=f.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.92
 n=f.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=8.4;n.inputs['Detail'].default_value=4
 tc=f.nodes.new('ShaderNodeTexCoord');f.links.new(tc.outputs['Object'],n.inputs['Vector'])
 r=f.nodes.new('ShaderNodeValToRGB')
 for a,k,t in zip(r.color_ramp.elements,(.61,1.22),(.07,.91)):a.position=t;a.color=(*(x*k for x in c),1)
 f.links.new(n.outputs['Fac'],r.inputs['Fac']);f.links.new(r.outputs[0],bs.inputs['Base Color'])
 b=f.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.19;b.inputs['Distance'].default_value=.04
 f.links.new(n.outputs['Fac'],b.inputs['Height']);f.links.new(b.outputs[0],bs.inputs['Normal'])
 return m
def mesh(n,V,F,K,smooth=False):
 m=bpy.data.meshes.new(P+n);m.from_pydata(V,[],F)
 for a in M:m.materials.append(a)
 for f,k in zip(m.polygons,K):f.material_index=k;f.use_smooth=smooth
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o);return o
def span(t,v):
 x=-181.55+18.19*t
 y=-60.87+1.08*t+.40*sin(t*8.9)+.22*sin(t*16.6+.2)
 env=sin(pi*t)**.48
 w0=min(y+62.54,.48+env*(.89+.28*sin(t*14.9)+.16*sin(t*27.3)))
 w1=min(-57.63-y,.52+env*(1.46+.43*sin(t*15.4+.2)+.26*sin(t*29-.40)))
 yy=y+(w0 if v<0 else w1)*v
 cut=(.10*exp(-((t-.44)/.064)**2)+.09*exp(-((t-.72)/.077)**2))
 low=(.20+.39*sin(t*8.3-.2)**2+.20*sin(t*13.55+.31)**2-cut)*env
 apron=(.16*exp(-((t-.23)/.11)**2-((v-.48)/.34)**2)+.12*exp(-((t-.67)/.13)**2-((v-.55)/.29)**2))*env
 z=-.028+(low+apron)*(1-v*v)**(1.58 if v<0 else 1.31)*(1+.14*sin(t*11+v*3)+.085*sin(t*61+v*6))
 z+=.035*sin(t*29.*pi+4*v)*(1-v*v)*env
 return x,yy,ground(x,yy),z
def earth():
 A=118;B=28;V=[];F=[];K=[]
 for k in (0,1):
  for i in range(A+1):
   t=i/A
   for j in range(B+1):
    v=2*j/B-1;x,y,b,z=span(t,v)
    V.append((x,y,b+(z if k==0 else -.29-.13*sin(pi*t))))
 q=(A+1)*(B+1)
 for i in range(A):
  t=(i+.5)/A
  for j in range(B):
   v=2*(j+.5)/B-1;h=i*(B+1)+j;g=(h,h+B+1,h+B+2,h+1)
   F.extend((g,tuple(q+k for k in g[::-1])))
   p=.16*sin(44*t+9*v)+.12*sin(89*t-7*v)+.081*cos(143*t+6*v)
   # Warm earth at the shaded erosion apron; spaced patches run up the moss face.
   shade=abs(v)+p+ .075*sin(t*13)
   kk=0 if shade>.94 else (1 if shade>.77 else (2 if shade>.51 else (4 if shade<.26 else 3)))
   K.extend((kk,0))
 for i in range(A):
  for j in (0,B):
   h=i*(B+1)+j;F.append((h,h+q,h+q+B+1,h+B+1));K.append(0)
 for i in (0,A):
  for j in range(B):
   h=i*(B+1)+j;F.append((h,h+1,h+1+q,h+q));K.append(0)
 return mesh('Continuous fitted moss-and-loam terrace',V,F,K,True)
def blade(V,F,K,p,ang,l,w,h,k):
 dx,dy=cos(ang),sin(ang);start=len(V)
 for t,s in ((0,.16),(.29,.97),(.62,.64),(.87,.33),(1,.033)):
  for r,d in ((-1,-1),(1,-1),(1,1),(-1,1)):
   offs=r*s*w
   V.append((p[0]+l*t*dx-offs*dy,p[1]+l*t*dy+offs*dx,p[2]+h*(1.64*t-.83*t*t)+d*.0039))
 F.append(tuple(start+i for i in (3,2,1,0)));K.append(k)
 for j in range(4):
  for i in range(4):F.append((start+4*j+i,start+4*j+(i+1)%4,start+4*(j+1)+(i+1)%4,start+4*(j+1)+i));K.append(k)
 F.append(tuple(start+16+i for i in range(4)));K.append(k)
def plants():
 u=Random(470247);V=[];F=[];K=[]
 hit=bvh([o for o in C.objects],R);positions=[]
 for j in range(500):
  i=(j%5);a,b=[(.10,.24),(.265,.405),(.445,.55),(.585,.74),(.79,.925)][i]
  t=u.uniform(a,b);v=u.uniform(-.62,.51);x,y,base,z=span(t,v)
  q=hit((x,y,23),(0,0,-1),8)
  if not q or z<.11 or any((X-x)**2+(Y-y)**2<.19**2 for X,Y,_ in positions):continue
  zz=q[0][2];positions.append((x,y,zz))
  hei=u.uniform(.117,.322);rad=u.uniform(.085,.239)
  for k in range(u.randint(4,7)):
   ang=k*2.399+u.uniform(-.24,.22);blade(V,F,K,(x,y,zz-.014),ang,rad*u.uniform(.63,1.2),u.uniform(.006,.014),hei*u.uniform(.55,1.18),5+k%2)
  if len(positions)==68:break
 o=mesh('Five sweeps of low woodland woodrush',V,F,K,True)
 o['tuft_data']=[float(a) for p in positions for a in p]
def build():
 global C,M
 C=bpy.data.collections.new(P+'West broadleaf margin | north lee drift terrace');S.collection.children.link(C)
 M=[mat('Rain-dark iron loam',(.292,.293,.203)),mat('Russet leaf mould',(.334,.318,.216)),
    mat('Shadowed terrace moss',(.296,.340,.202)),mat('Sage wood moss',(.320,.379,.221)),
    mat('Pale mustard moss',(.348,.405,.224)),mat('Rush blades in shade',(.219,.310,.110)),mat('Pale rush tips',(.389,.445,.179))]
 earth();plants()
def qa():
 objs=[o for o in S.objects if o.name.startswith(P)];assert len(objs)==2
 for o in objs:
  b=bmesh.new();b.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name;b.free()
  for w in o.data.vertices:
   x,y,z=w.co;assert -181.61<x<-163.27 and -62.64<y<-57.55 and 15.9<z<20.2,(o.name,tuple(w.co))
 n=bvh(objs,R);e=bvh([o for o in objs if 'Continuous' in o.name],R)
 bearing=0;feather=0;apron=0
 for i in range(1,99):
  t=i*.01
  for v in (-.75,-.50,-.25,0,.25,.5,.75):
   x,y,z,h=span(t,v)
   top=e((x,y,z+1.3),(0,0,-1),1.5);bot=e((x,y,z-.53),(0,0,1),.54)
   assert top and bot and bot[0][2]<z-.20 and abs(top[0][2]-z-h)<.052,(t,v,top,bot)
   bearing+=1
  for v in (-.984,.984):
   x,y,z,h=span(t,v)
   q=e((x,y,z+1.2),(0,0,-1),1.3)
   if q:assert q[0][2]<z+.01,(t,v,q,z);feather+=1
 for i in range(101):
  x=-182.1+i*.195
  for y in (-63.29,-62.95,-62.66,-57.48,-57.23):
   assert not n((x,y,24),(0,0,-1),9)
   apron+=1
 tufts=list(next(o['tuft_data'] for o in objs if 'woodrush' in o.name))
 for x,y,z in zip(tufts[::3],tufts[1::3],tufts[2::3]):
  p=e((x,y,24),(0,0,-1),9);assert p and abs(z-p[0][2])<.0001
 assert len(tufts)==204 and feather>=190,(len(tufts),feather)
 return dict(stage='S470',terrace_length_m=18.19,one_continuous_terrain_mesh=True,closed_woodrush_tufts=len(tufts)//3,terrain_bearing_probes=bearing,buried_feather_probes=feather,clear_old_tree_and_meadow_apron_probes=apron,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S470 Western woodland terrace']='One tapering lee terrace follows the actual V002 ground north of the S129 broadleaf line. Contrasting moss and five woodrush sweeps remain well short of the old trunk line and meadow apron.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
