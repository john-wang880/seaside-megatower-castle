"""S499 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S499 | '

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
from math import sin,cos,tau
R=((22.5,24.03),(39.40,41.12),(29.55,30.98))
A=Vector; X=23.520;Y=40.344;Z=29.944
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith('S283 |')],R)
def xyz(x,y,z):return A((X+x,Y+y,Z+z))
def lat(x,y,prof,n=32,sq=1,yr=1):
 def p(t):return math.copysign(abs(t)**sq,t)
 return [[xyz(x+r*p(cos(tau*i/n)),y+r*yr*p(sin(tau*i/n)),z)for i in range(n)]for z,r in prof]
def tube(pts,rad,N=10):
 rings=[]
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  u=t.cross(A((0,0,1)) if abs(t.z)<.91 else A((0,1,0))).normalized();v=t.cross(u)
  rings.append([p+rad[i]*(u*cos(tau*j/N)+v*sin(tau*j/N)) for j in range(N)])
 return rings
def build():
 C=bpy.data.collections.new(P+'Pantry loading pocket balance');S.collection.children.link(C);M=[]
 for n,rgb,rgh,metal in [
 ('Oiled dark oak',(.235,.116,.049),.58,0),('Old bronze',(.40,.206,.099),.54,.68),
 ('Worn copper',(.68,.316,.148),.39,.67),('Burnished rim',(.79,.49,.25),.29,.72),
 ('Muted verdigris',(.167,.371,.298),.58,.26),('Black iron weights',(.164,.16,.148),.62,.71),
 ('Bone inventory studs',(.775,.664,.447),.49,0),('Braided flax',(.49,.342,.166),.89,0)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True;k=m.node_tree;s=k.nodes.get('Principled BSDF')
  s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rgh
  t=k.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=62 if metal else 29;t.inputs['Detail'].default_value=2.4
  v=k.nodes.new('ShaderNodeValToRGB')
  for e,f in zip(v.color_ramp.elements,(.63,1.17)):e.color=(*(q*f for q in rgb),1)
  bump=k.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.003
  k.links.new(t.outputs['Fac'],v.inputs[0]);k.links.new(v.outputs[0],s.inputs['Base Color']);k.links.new(t.outputs['Fac'],bump.inputs['Height']);k.links.new(bump.outputs[0],s.inputs['Normal']);M.append(m)
 def batch(n,parts):
  V=[];F=[];K=[]
  for rings,c in parts:
   N=len(rings[0]);q=len(rings);o=len(V);V.extend(sum(rings,[]))
   if isinstance(c,int):c=[c]*q
   F.append(tuple(o+i for i in reversed(range(N))));K.append(c[0])
   for j in range(q-1):
    for i in range(N):
     k=(i+1)%N;F.append((o+j*N+i,o+j*N+k,o+(j+1)*N+k,o+(j+1)*N+i));K.append(c[j])
   F.append(tuple(o+(q-1)*N+i for i in range(N)));K.append(c[-1])
  m=bpy.data.meshes.new(P+n);m.from_pydata(V,[],F)
  for mat in M:m.materials.append(mat)
  for f,k in zip(m.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  obj=bpy.data.objects.new(P+n,m);C.objects.link(obj)
 batch('Low octagonal wood plinth and old bronze mast',[
  (lat(0,0,[(-.001,.151),(.012,.165),(.038,.166),(.054,.153),(.059,.141)],8,.75,1.23),[0,0,1,0,0]),
  (lat(0,0,[(.056,.080),(.070,.088),(.088,.087),(.102,.063),(.116,.053),(.147,.045),(.182,.041),(.452,.023),(.511,.029),(.583,.026),(.628,.020)],26),[1,2,4,1,1,2,1,2,1,1,2])])
 batch('Forged curved beam and pinned pivot',[
  (tube([xyz(0,y,z) for y,z in [(-.278,.500),(-.234,.524),(-.166,.529),(-.083,.556),(0,.576),(.083,.555),(.166,.527),(.24,.513),(.278,.486)]],[.009,.014,.013,.014,.032,.014,.013,.012,.009]),[1,2,1,2,1,2,1,2,1]),
  (tube([xyz(x,0,.577) for x in (-.045,-.034,.036,.045)],[.022,.026,.026,.020],20),[3,1,3,3]),
  (lat(0,0,[(.626,.022),(.633,.031),(.645,.031),(.670,.014),(.683,.002)],24),[1,3,2,2,2]),
  (tube([xyz(-.033,0,z)for z in (.581,.610,.643)],[.007,.006,.001],8),3)])
 for ix,(y,k,h) in enumerate([(-.278,.500,.226),(.278,.486,.205)],1):
  batch('Double wall hammered copper pan '+str(ix),[
   (lat(0,y,[(h,.027),(h+.010,.058),(h+.027,.099),(h+.050,.121),(h+.062,.124),(h+.069,.120),(h+.068,.113),(h+.050,.112),(h+.035,.085),(h+.020,.042),(h+.016,.020)],52),[1,2,2,2,3,3,3,2,2,2,2]),
   (lat(0,y,[(h-.006,.046),(h+.005,.058),(h+.015,.056)],31),[4,1,1])])
  strips=[]
  for rad in (.7,2.794,4.888):
   u=cos(rad);v=sin(rad)
   p=[xyz(.006*u,y+.006*v,k-.017),xyz(.034*u,y+.034*v,k-.090),xyz(.084*u,y+.084*v,h+.127),xyz(.120*u,y+.120*v,h+.063)]
   strips.append((tube(p,[.006,.0049,.0044,.005],9),[3,7,7,1]))
   strips.append((lat(.115*u,y+.115*v,[(h+.057,.010),(h+.066,.010),(h+.077,.006)],12),[1,3,1]))
  strips.append((lat(0,y,[(k-.026,.016),(k-.014,.019),(k+.005,.014)],17),[1,3,1]))
  batch('Suspended three flax cords and eyelets '+str(ix),strips)
 # A separate shallow fitted tray of five weights on the intake side.
 batch('Tidewood tray with inlaid counters',[
  (lat(.003,-.575,[(-.001,.125),(.017,.138),(.038,.137),(.044,.133),(.045,.124),(.028,.121),(.024,.107)],12,.53,1.32),[0,1,0,1,0,0,0]),
  (lat(-.076,-.574,[(.027,.024),(.030,.024),(.034,.021)],16),[0,6,6])])
 W=[]
 for i,(x,y,r,h) in enumerate(((.004,-.643,.040,.068),(.024,-.545,.033,.058),(-.023,-.702,.020,.040),(.045,-.604,.022,.043),(-.039,-.525,.024,.048))):
  W.append((lat(x,y,[(.025,r*.9),(.032,r),(.039,r),(.025+h,r*.68),(.031+h,r*.62)],8,.92),[5,5,5,1,3]))
  for j in range(1+i%3):W.append((lat(x,y-.011+j*.010,[(.030+h,.0030),(.032+h,.0034),(.034+h,.0024)],8),6))
 batch('Five dressed iron weights with bone count marks',W)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==8,len(obs)
 H=bvh(obs,R);check=seat=0
 other=bvh([o for o in old if not o.name.startswith('S283 |')],R)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1.e-7 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
  for v in o.data.vertices:
   x,y,z=v.co
   assert 23.348<x<23.75 and 39.57<y<40.77 and 29.940<z<30.63,(o.name,x,y,z)
   if z<29.945:
    hit=G((x,y,30.07),(0,0,-1),.15);assert hit and abs(hit[0][2]-Z)<.006,(o.name,x,y,z,hit);seat+=1
 for x0,x1,y0,y1 in ((22.60,23.25,39.45,41.04),(23.30,23.77,40.79,40.94),(23.30,23.77,39.54,39.56)):
  for i in range(20):
   for j in range(18):
    p=(x0+(x1-x0)*i/19,y0+(y1-y0)*j/17,30.98)
    assert not H(p,(0,0,-1),1.43),p
    check+=1
 for y in (40.344-.278,40.344+.278):
  p=(X,y,30.8);h=other(p,(0,0,-1),.849)
  assert not h,(y,h)
 assert seat>=20,seat
 return dict(stage='S499',pantry_balance_pans=2,counted_weights=5,closed_mesh_batches=len(obs),ledge_seat_probes=seat,approach_hinge_and_work_edge_probes=check,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S499 Small pantry balance']='Two suspended copper pans, a pegged bronze beam and five hand marked weights on the existing S283 folding ledge. Old kitchen, ledge and approaches retained.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
