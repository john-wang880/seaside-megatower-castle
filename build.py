"""S497 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S497 | '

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
from math import cos,sin,pi,tau,sqrt
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((12.60,15.80),(42.10,44.25),(28.9,31.25))
old=[o for o in S.objects if not o.name.startswith(P)]
G=bvh([o for o in old if o.name.startswith(('S89 | family sitting room floor border','S89 | north wing continuous floor'))],R)
C0=Vector((15.035,42.747,29.008));ST=Vector((14.192,43.46,29.008))
def A(x,y,z):return Vector((x,y,z))
def score(x,h,d=0):
 return C0+A(x,.151-.57*h+d,1.058+.83*h+.58*d)
def build():
 C=bpy.data.collections.new(P+'Tidewood stand and spare seat near the family harp');S.collection.children.link(C);M=[]
 for n,rgb,rgh,metal in [
  ('Smoked oak soundwood',(.29,.163,.082),.61,0),('Dark oil-rubbed oak',(.192,.099,.046),.55,0),('Old brass and binding',(.60,.40,.168),.38,.67),
  ('Smoothed parchment',(.779,.655,.428),.77,0),('Thin white-gold page edges',(.841,.755,.552),.81,0),('Notation ink',(.104,.094,.072),.70,0),
  ('Russet leather seat',(.396,.176,.109),.66,0),('Seagreen faience',(.149,.404,.367),.41,0),('Dyed flax slip',(.307,.224,.316),.84,0),('Light bone tooling',(.680,.563,.361),.73,0)]:
  ma=bpy.data.materials.new(P+n);ma.diffuse_color=(*rgb,1);ma.use_nodes=True
  T=ma.node_tree;s=T.nodes.get('Principled BSDF');s.inputs['Roughness'].default_value=rgh;s.inputs['Metallic'].default_value=metal
  c=T.nodes.new('ShaderNodeTexCoord');t=T.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=19;t.inputs['Detail'].default_value=3.2
  k=T.nodes.new('ShaderNodeVectorMath');k.operation='MULTIPLY';k.inputs[1].default_value=(4.0,10.0,2.0) if 'oak' in n else (7,7,7)
  v=T.nodes.new('ShaderNodeValToRGB')
  for e,f in zip(v.color_ramp.elements,(.74,1.18)):e.color=(*(q*f for q in rgb),1)
  bump=T.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.004
  T.links.new(c.outputs['Object'],k.inputs[0]);T.links.new(k.outputs[0],t.inputs['Vector']);T.links.new(t.outputs['Fac'],v.inputs[0])
  T.links.new(v.outputs[0],s.inputs['Base Color']);T.links.new(t.outputs['Fac'],bump.inputs['Height']);T.links.new(bump.outputs[0],s.inputs['Normal']);M.append(ma)
 def geo(n,V,F,K):
  m=bpy.data.meshes.new(P+n);m.from_pydata(V,[],F)
  for ma in M:m.materials.append(ma)
  for f,k in zip(m.polygons,K):f.material_index=k
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  ob=bpy.data.objects.new(P+n,m);C.objects.link(ob)
 def batch(n,spec):
  V=[];F=[];K=[]
  for rings,co in spec:
   N=len(rings[0]);q=len(rings);o=len(V);V.extend(sum(rings,[]))
   if not isinstance(co,list):co=[co]*q
   F.append(tuple(o+i for i in reversed(range(N))));K.append(co[0])
   for j in range(q-1):
    for i in range(N):
     k=(i+1)%N;F.append((o+j*N+i,o+j*N+k,o+(j+1)*N+k,o+(j+1)*N+i));K.append(co[j])
   F.append(tuple(o+(q-1)*N+i for i in range(N)));K.append(co[-1])
  geo(n,V,F,K)
 def tube(pts,radii,U=10):
  rings=[]
  for i,p in enumerate(pts):
   q=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
   u=q.cross(A(0,1,0)if abs(q.y)<.92 else A(0,0,1)).normalized();v=q.cross(u)
   rings.append([p+radii[i]*(u*cos(tau*j/U)+v*sin(tau*j/U))for j in range(U)])
  return rings
 def round_low(c,p,N=40,sq=1.):
  return [[c+A(rx*(abs(cos(tau*i/N))**sq)*(1 if cos(tau*i/N)>=0 else -1),ry*(abs(sin(tau*i/N))**sq)*(1 if sin(tau*i/N)>=0 else -1),z) for i in range(N)]for z,rx,ry in p]
 # Broad underside feet and tapered tidewood shank.
 batch('Faceted block and turned tidewood mast',[(round_low(C0,[(-.004,.162,.151),(.012,.176,.160),(.055,.176,.160),(.083,.122,.116),(.108,.089,.078),(.165,.073,.071),(.265,.055,.052),(.565,.047,.045),(.864,.043,.046),(.949,.062,.061),(1.076,.069,.066)],8,.86),[1,0,1,2,0,1,0,0,0,2,1])])
 feet=[]
 for q in (.19,2.229,4.293):
  u=A(cos(q),sin(q),0)
  pts=[C0+u*(f*.280)+A(0,0,z)for f,z in [(.22,.121),(.42,.093),(.63,.057),(.84,.043),(1.0,.038)]]
  feet.append((tube(pts,[.052,.047,.039,.026,.017],10),[1,0,0,1,1]))
  feet.append((round_low(C0+u*.254,[(-.004,.048,.038),(.012,.054,.044),(.036,.045,.036),(.046,.038,.031)],18),[2,1,0,1]))
 batch('Three curving tidewood feet with sunk bronze shoes',feet)
 collars=[]
 for z in (.121,.315,.875,1.018):
  collars.append((round_low(C0,[(z-.014,.049,.049),(z-.006,.055,.055),(z+.009,.054,.054),(z+.015,.046,.046)],32),2))
 batch('Four fitted brass ferrules',collars)
 # Local score panel planes.
 D=[(-.358,-.032),(.358,-.032),(.376,-.010),(.376,.375),(.347,.393),(.280,.393),(.202,.364),(-.202,.364),(-.284,.393),(-.354,.393),(-.376,.371),(-.376,-.011)]
 def fac(pts,de,co):
  return ([[score(x,z,d)for x,z in pts]for d in de],co)
 batch('Shaped wide lectern back with inlaid scrolling wings',[fac(D,[-.051,-.018],0),fac([(x*.969,z*.978)for x,z in D],[-.019,-.010],2),fac([(x*.931,z*.958+.003)for x,z in D],[-.011,-.006],1)])
 rail=[(-.366,-.034),(.366,-.034),(.366,-.012),(.354,.005),(-.354,.005),(-.366,-.012)]
 batch('Pinned saddle joining the lectern and mast head',[
  (tube([C0+A(0,0,1.008),C0+A(0,.043,1.041),score(0,.082,-.036)],[.028,.027,.025],10),1),
  *[(tube([C0+A(.019*d,.037,1.033),score(.084*d,.072,-.070),score(.166*d,.100,-.038)],[.015,.016,.012],8),2) for d in (-1,1)]])
 batch('Beaded bottom ledge and two brass crooks',[fac(rail,[-.016,.042],0)]+[(tube([score(x,h,d)for h,d in [(-.027,-.005),(-.022,.035),(.006,.046),(.026,.031),(.035,.018)]],[.010,.009,.008,.006,.0042]),2)for x in (-.277,.277)])
 # Open bound score with page curl and a fine flat upper edge.
 batch('Indigo linen score cover and visible spine',[fac([(-.295,.006),(.295,.006),(.295,.341),(-.295,.341)],[-.009,.005],8),(tube([score(0,z,.011)for z in (.012,.109,.227,.338)],[.013,.010,.010,.013],10),2)])
 def paper(x,z):
  return .014+.014*exp0(-abs(x)/.035)+.012*max(0,(abs(x)-.223)/.055)**1.9+.004*sin(x*17+z*11)
 def exp0(v):
  from math import exp
  return exp(v)
 for sg in (-1,1):
  V=[];F=[];K=[];N=21;L=22
  for d in (-.008,0):
   for j in range(L+1):
    b=j/L
    for i in range(N+1):
     a=i/N;x=sg*(.007+.278*a+.0014*sin(b*23)*(a*a));z=.012+.321*b+.0017*sin(a*13.4)*(1-2*b)*a
     V.append(score(x,z,paper(x,z)+d))
  Q=(N+1)*(L+1)
  for j in range(L):
   for i in range(N):
    b=j*(N+1)+i;f=(b,b+1,b+N+2,b+N+1);F.extend((f,tuple(k+Q for k in f[::-1])));K.extend((4,3))
  edge=list(range(N+1))+[j*(N+1)+N for j in range(1,L+1)]+[L*(N+1)+i for i in range(N-1,-1,-1)]+[j*(N+1) for j in range(L-1,0,-1)]
  for a,b in zip(edge,edge[1:]+edge[:1]):F.append((a,a+Q,b+Q,b));K.append(4)
  geo('Gently curled parchment half '+str(sg),V,F,K)
 marks=[]
 melody=[[0,2,4,5,4,2,0],[-1,0,2,4,3,2,1],[0,4,2,3,2,1,0],[-2,0,3,4,6,4,2]]
 for sg in (-1,1):
  x0=-.265 if sg<0 else .027
  for j,z0 in enumerate((.228,.124,.040)):
   for k in range(5):
    z=z0+.009*k;xx=[x0+.237*h/21 for h in range(22)]
    marks.append((tube([score(x,z,paper(x,z)+.0015)for x in xx],[.00114]*22,6),5))
   for k,p in enumerate(melody[(j+int(sg>0))%4]):
    h=z0+.0045*p;x=x0+.025+k*.0281
    oval=[(x+.0058*cos(tau*m/12),h+.0041*sin(tau*m/12)-.0022*cos(tau*m/12))for m in range(12)]
    marks.append(fac(oval,[paper(x,h)+.001,paper(x,h)+.003],5))
    X=x+.005
    marks.append((tube([score(X,h,paper(X,h)+.002),score(X,h+.023,paper(X,h+.023)+.002)],[.0014,.0014],6),5))
   for u in (.111,.209):
    x=x0+u;marks.append((tube([score(x,z0+.002,paper(x,z0+.002)+.001),score(x,z0+.036,paper(x,z0+.036)+.0014)],[.00115,.00115],6),5))
 batch('Original musical staff, notes and divisions',marks)
 # Stool is removable. Three low curved legs and a leather cushion set low for a seated player.
 st=[]
 for q in (.10,2.194,4.289):
  u=A(cos(q),sin(q),0)
  st.append((tube([ST+u*f+A(0,0,z)for f,z in [(.186,.031),(.167,.114),(.137,.273),(.134,.401)]],[.034,.032,.028,.043],12),[1,0,0,1]))
  st.append((round_low(ST+u*.187,[(-.004,.040,.038),(.008,.044,.042),(.032,.032,.031)],22),[1,2,1]))
 batch('Three carved stool legs with pegged floor shoes',st)
 batch('Turned stool seat and raised russet leather pad',[(round_low(ST,[(.385,.185,.171),(.411,.227,.204),(.429,.226,.204),(.445,.215,.192)],48),[1,0,2,1]),(round_low(ST,[(.440,.213,.193),(.455,.229,.208),(.482,.225,.202),(.505,.192,.178),(.511,.169,.149)],48),[6,6,6,6,6])])
 R=48;p=[ST+A(.218*cos(tau*i/R),.195*sin(tau*i/R),.479)for i in range(R+1)]
 # Closed leather piping loop, using a seam butt at the back.
 batch('Pale leather seat piping and ten setting studs',[(tube(p[:-1],[.0049]*R,8),9)]+[(round_low(ST+A(.199*cos(tau*i/10),.175*sin(tau*i/10),0),[(.486,.006,.006),(.498,.008,.008),(.503,.004,.004)],14),2)for i in range(10)])
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==13,len(obs)
 H=bvh(obs,R);coll=bvh([o for o in old if o.name.startswith(('S149 |','S189 |','S463 |','S89 | window side settee'))],R)
 seat=clear=0
 for ob in obs:
  bm=bmesh.new();bm.from_mesh(ob.data);assert bm.calc_volume(signed=True)>1.e-7 and all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name;bm.free()
  for v in ob.data.vertices:
   x,y,z=v.co;assert 13.94<x<15.44 and 42.46<y<43.82 and 29.001<z<30.49,(ob.name,x,y,z)
   if z<29.008:
    g=G((x,y,29.125),(0,0,-1),.18);assert g and 29.005<g[0][2]<29.012,(ob.name,x,y,z,g);seat+=1
 for x0,x1,y0,y1 in ((12.70,14.50,42.16,42.99),(14.45,14.67,43.06,44.12),(14.80,15.58,43.25,44.16),(14.80,15.55,42.11,42.431)):
  for i in range(18):
   for j in range(15):
    x=x0+(x1-x0)*i/17;y=y0+(y1-y0)*j/14
    assert not H((x,y,31.1),(0,0,-1),2.1),(x,y)
    clear+=1
 assert seat==128,seat
 return dict(stage='S497',fitted_stand_and_stool=2,closed_mesh_batches=len(obs),floor_bearing_probes=seat,clear_harp_window_seat_access_probes=clear,original_notation_pages=2,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S497 Music stand and sheet beside the family harp']='Oiled tidewood stand with two pages of original modelled musical notes, and a separate russet leather stool. Existing harp strings, room, bookcase, plants and routes retained.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
