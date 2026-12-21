"""S538 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S538 | '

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
A=sys.argv[sys.argv.index('--')+1:];out=Path(A[0]);verify='verify' in A
R=((23.96,25.87),(54.50,56.43),(28.94,31.43))
old=[o for o in S.objects if not o.name.startswith(P)]
E=bvh(old,R)
Rc=(24.09,25.74)
def build():
 C=bpy.data.collections.new(P+'Fitted guest crosshall wet-cloak station');S.collection.children.link(C)
 M=[]
 for n,c,r in [
  ('dressed shellstone',(.69,.593,.446),.86),('old slate undercut',(.342,.351,.331),.88),('sea green glazed field',(.181,.325,.346),.74),('old chestnut',(.331,.203,.126),.76),('waxed edge',(.463,.305,.176),.65),('antiqued bronze',(.520,.405,.226),.55),('indigo wool',(.116,.198,.285),.90),('indigo lit pleat',(.152,.264,.339),.91),('madder wool',(.421,.225,.172),.89),('madder lit pleat',(.536,.307,.211),.91),('pale woven selvage',(.635,.538,.340),.91),('dark lining',(.178,.167,.145),.88)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
  if n=='antiqued bronze':b.inputs['Metallic'].default_value=.48
  M.append(m)
 def mesh(n,q):
  V,F,K=q;name=P+n;d=bpy.data.meshes.new(name);d.from_pydata(V,[],F);d.update()
  for m in M:d.materials.append(m)
  for f,k in zip(d.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  o=bpy.data.objects.new(name,d);C.objects.link(o)
 def rings(n,verts,idx,cap,close=True):
  N=len(verts[0]);L=len(verts)
  f=[];k=[];v=[p for row in verts for p in row]
  for i in range(L if close else L-1):
   r=(i+1)%L
   for j in range(N):
    a=(j+1)%N;f.append((i*N+j,i*N+a,r*N+a,r*N+j));k.append(idx[i])
  if not close:
   f.extend((tuple(reversed(range(N))),tuple(range((L-1)*N,L*N))));k.extend(cap)
  mesh(n,[v,f,k])
 def rounded(x0,x1,y0,y1,z,c):
  return [(x0+c,y0,z),(x1-c,y0,z),(x1,y0+c,z),(x1,y1-c,z),(x1-c,y1,z),(x0+c,y1,z),(x0,y1-c,z),(x0,y0+c,z)]
 def box(n,d,c,k0,k1):
  x0,x1,y0,y1,z0,z1=d;b=min(c,.15*(x1-x0),.15*(y1-y0),.15*(z1-z0))
  def i(z,s):return rounded(x0+s,x1-s,y0+s,y1-s,z,b*.9)
  rings(n,[i(z0,b),i(z0+b,0),i(z1-b,0),i(z1,b)],[k0,k1,k0],[k0,k1],False)
 # A hollow raised shellstone drip tray, closed as one mesh with a shallow inner bowl.
 def rr(d,z,c):return rounded(Rc[0]+d,Rc[1]-d,55.781+d,56.291-d,z,c)
 rings('Monolithic shellstone drip tray with raised return',[
  rr(.028,28.986,.031),rr(0,29.050,.038),rr(.004,29.125,.039),rr(.057,29.125,.042),rr(.098,29.047,.044),rr(.16,29.029,.046)],
  [1,0,0,2,2,2],[1,2],False)
 # Open oak boot grate stands just above the bowl on twin runners.
 for x in (24.265,25.565):
  box('Removable grate end runner '+str(x),(x-.034,x+.034,55.893,56.184,29.044,29.093),.011,3,3)
 for j in range(5):
  y=55.905+j*.062;box('Lift-out boot grate slat '+str(j+1),(24.217,25.610,y,y+.042,29.088,29.116),.008,3,4)
 # Low-profile stone protection and oak clothes rail in a neighboring wall bay.
 box('Glazed salt-splash backboard',(24.124,25.706,56.231,56.308,29.135,30.886),.013,1,2)
 for s,x in enumerate((24.139,25.691)):
  box('Narrow shellstone edge '+str(s+1),(x-.033,x+.033,56.207,56.309,29.126,30.881),.011,0,0)
 box('Double-beveled oak pegboard',(24.14,25.69,56.158,56.302,30.871,31.079),.021,3,4)
 box('Oak pegboard cap',(24.105,25.725,56.137,56.311,31.056,31.119),.022,3,4)
 def tube(n,points,rs,k):
  rows=[]
  for i,p in enumerate(points):
   t=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
   a=Vector((1,0,0));b=t.cross(a).normalized()
   rows.append([tuple(p+r*(cos(j*pi/6)*a+sin(j*pi/6)*b)) for j in range(12) for r in [rs[i]]])
  rings(n,rows,[k]*len(rows),[k,k],False)
 for i,x in enumerate((24.343,24.716,25.113,25.491)):
  tube('Curved double-radius bronze peg '+str(i+1),[Vector((x,y,z)) for y,z in [(56.208,30.962),(56.161,30.962),(56.098,30.952),(56.016,30.923),(55.970,30.937),(55.948,30.985),(55.951,31.012)]],[.052,.039,.018,.018,.020,.021,.011],5)
 # Layered, sewn wool shells: irregular hems and compressed folds at hanging points.
 for i,(x,H,W) in enumerate(((24.716,1.050,.284),(25.491,.890,.254))):
  m=38;n=30
  def p(u,t,ds):
   spread=.049+(W-.049)*(sin(t*pi/2)**.78)
   rnd=sin(u*8.5+i*.62)*.018*t+sin(u*4.2+i)*.014*t
   X=x+spread*u+(sin(3.1*t+i)*.018*t)+rnd
   Y=55.977+.090*sin(t*pi*.61)+.049*sin(13.4*u+i+.52*t)*(sin(t*pi*.93)**.48)+.016*cos(31*u-1.4*t)*t+.017*u*u+ds
   Z=30.926-H*t+.078*t**6*abs(u)**1.5+.030*t**3*sin(9*u+i)+.024*(1-t)**2*cos(2.1*u)
   return X,Y,Z
  V=[p(-1+2*j/m,k/n,d) for d in (-.009,.009) for k in range(n+1) for j in range(m+1)]
  I=(m+1)*(n+1);F=[];K=[]
  for s in (0,1):
   for k in range(n):
    for j in range(m):
     a=s*I+k*(m+1)+j;b=a+m+1;F.append((a,a+1,b+1,b))
     K.append(11 if s else (10 if j in (0,m-1) or k in (n-2,) else 6+2*i+(cos((j/m*2-1)*13.4+i+.52*k/n)>.38)))
  edge=[j for j in range(m)]+[k*(m+1)+m for k in range(n)]+[n*(m+1)+j for j in range(m,0,-1)]+[k*(m+1) for k in range(n,0,-1)]
  for j,a in enumerate(edge):
   b=edge[(j+1)%len(edge)];F.append((a,b,b+I,a+I));K.append(10)
  mesh(('Indigo','Madder')[i]+' folded wool cloak with woven edge',[V,F,K])
def qa():
 obs=sorted((o for o in S.objects if o.name.startswith(P)),key=lambda o:o.name);assert len(obs)==19,len(obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>1e-6 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name;bm.free()
 N=bvh(obs,R);walls=bed=aisle=hooks=shelf=existing=0
 for x in (24.18,24.26,24.55,24.85,25.15,25.41,25.62):
  for z in (29.335,29.485,29.66,29.84,30.17,30.59,30.78,30.843,31.021):
   a=E((x,55.75,z),(0,1,0),.615)
   assert a and 'crosshall wall pier' in a[1] and abs(a[0][1]-56.3)<.013,(x,z,a);walls+=1
   b=N((x,55.75,z),(0,1,0),.615)
   assert b,(x,z)
  for y in (55.847,55.915,56.013,56.091,56.176,56.226):
   a=E((x,y,29.24),(0,0,-1),.33);b=N((x,y,28.963),(0,0,1),.066)
   assert a and abs(a[0][2]-29)<.01 and b and b[0][2]<29,(x,y,a,b);bed+=1
 for x in (24.343,24.716,25.113,25.491):
  b=N((x,55.836,30.949),(0,1,0),.24);assert b and ('bronze peg' in b[1] or 'wool cloak' in b[1]),(x,b);hooks+=1
 for i in range(5):
  for x in (24.24,24.45,24.7,24.97,25.26,25.51):
   y=55.925+i*.062
   b=N((x,y,29.262),(0,0,-1),.27)
   assert b and 'grate slat' in b[1],(x,y,b);shelf+=1
 for i in range(43):
  x=23.98+i*.043
  for y in (54.64,54.85,55.06,55.27,55.48,55.65,55.72):
   assert not N((x,y,31.36),(0,0,-1),2.43),(x,y)
   aisle+=1
 for x in (23.98,25.80):
  for z in (29.1,29.4,29.75,30.13,30.58,30.99,31.245):
   assert not N((x,55.46,z),(0,1,0),.82);existing+=1
 return dict(stage='S538',closed_mesh_parts=len(obs),new_bearing_contacts=bed,existing_wall_checks=walls,hook_probes=hooks,open_grate_surface_probes=shelf,unobstructed_aisle_probes=aisle,outer_bay_exclusion_probes=existing,old_mesh_digest=digest())
h=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==h
if not verify:
 S['S538 Guest crosshall wet-cloak station']='Four bronze pegs, two wool cloaks, shallow shellstone drip tray and removable oak grate beside the waiting bay. Guest and wash doors stay clear; this is static geometry.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
