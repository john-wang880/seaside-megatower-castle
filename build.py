"""S493 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S493 | '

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
from math import sin,cos,pi,sqrt,tau
from random import Random
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
C0=(21.006,67.806,29.8)
def W(x,y,z):return (.55*x+C0[0],.62*y+C0[1],z+C0[2])
def slope(x,y):return .050+.285*(y+.245)
def aheight(x,y):return slope(x,y)+.005
def paper(x,y):return aheight(x,y)+.005+.011*max(0.,(x-.16)/.104)**2+.015*max(0.,(-y-.156)/.045)**2
r=Random(4934)
def build():
 C=bpy.data.collections.new(P+'Guest study dispatch writing set');S.collection.children.link(C)
 mats=[]
 for n,rgb,gr,metal in [
  ('Smoked oak',(.19,.096,.050),24,0),('Quarter-sawn dark oak',(.132,.057,.027),30,0),('Cut brass',(.53,.34,.14),29,.70),('Faience sea-green',(.084,.364,.346),32,0),('Deep green baize',(.089,.231,.172),76,0),('Faintly foxed vellum',(.75,.627,.407),85,0),('Illuminated vellum edge',(.83,.723,.502),83,0),('Carbon ink',(.069,.073,.059),50,0),('Shore-green pigment',(.16,.337,.263),49,0),('Antique red wax',(.405,.102,.071),65,0),('Ivory used quill',(.734,.690,.559),48,0),('Umber feather ribs',(.340,.282,.215),56,0),('Dark pointed quill',(.148,.122,.093),39,0),('Ceramic navy drip well',(.087,.174,.196),34,0)]:
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
  T=m.node_tree;b=T.nodes.get('Principled BSDF');b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=gr/100
  N=T.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=21 if 'oak' not in n else 8;N.inputs['Detail'].default_value=3.1
  Q=T.nodes.new('ShaderNodeTexCoord');V=T.nodes.new('ShaderNodeVectorMath');V.operation='MULTIPLY';V.inputs[1].default_value=(2.5,11,8) if 'oak' in n else (5,5,5)
  R=T.nodes.new('ShaderNodeValToRGB')
  for e,k in zip(R.color_ramp.elements,(.77,1.18)):e.color=(*(v*k for v in rgb),1)
  U=T.nodes.new('ShaderNodeBump');U.inputs['Distance'].default_value=.0014;U.inputs['Strength'].default_value=.2
  T.links.new(Q.outputs['Object'],V.inputs[0]);T.links.new(V.outputs[0],N.inputs['Vector']);T.links.new(N.outputs['Fac'],R.inputs['Fac']);T.links.new(R.outputs[0],b.inputs['Base Color']);T.links.new(N.outputs['Fac'],U.inputs['Height']);T.links.new(U.outputs[0],b.inputs['Normal']);mats.append(m)
 def mesh(n,V,F,M):
  me=bpy.data.meshes.new(P+n);me.from_pydata([W(*v) for v in V],[],F)
  for i in sorted(set(M)):me.materials.append(mats[i])
  inds={i:j for j,i in enumerate(sorted(set(M)))}
  for f,i in zip(me.polygons,M):f.material_index=inds[i]
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  ob=bpy.data.objects.new(P+n,me);C.objects.link(ob);return ob
 def loft(n,rings,col,mat2=None):
  N=len(rings[0]);q=len(rings)
  assert all(len(p)==N for p in rings)
  V=sum(rings,[]);F=[tuple(reversed(range(N)))];M=[col]
  for j in range(q-1):
   for i in range(N):
    k=(i+1)%N;F.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i));M.append(mat2[j] if mat2 else col)
  F.append(tuple(range((q-1)*N,q*N)));M.append(mat2[-1] if mat2 else col)
  return mesh(n,V,F,M)
 def oval(n,x,y,ps,col,asp=1,pat=None,N=40):
  return loft(n,[[(x+d*cos(tau*k/N),y+asp*d*sin(tau*k/N),z) for k in range(N)] for z,d in ps],col,pat)
 def rounded(x,y,w,h,rad,z):
  pts=[]
  for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
   for k in range(7):
    u=(j+(k/6))*pi/2;X=x+a*(w/2-rad)+rad*cos(u);Y=y+b*(h/2-rad)+rad*sin(u)
    pts.append((X,Y,z(X,Y) if callable(z) else z))
  return pts
 def box(n,x,y,w,h,lo,hi,col,r=.018):
  return loft(n,[rounded(x,y,w,h,r,lo),rounded(x,y,w-.012,h-.012,max(.004,r-.006),hi)],col)
 def tube_batch(n,ss,col,sides=8):
  V=[];F=[]
  for points,radii in ss:
   off=len(V)
   for j,(p,d) in enumerate(zip(points,radii)):
    t=(Vector(points[min(j+1,len(points)-1)])-Vector(points[max(j-1,0)])).normalized()
    q=t.cross(Vector((0,0,1) if abs(t.z)<.91 else (1,0,0))).normalized();w=t.cross(q)
    V.extend(tuple(Vector(p)+d*(cos(k*tau/sides)*q+sin(k*tau/sides)*w)) for k in range(sides))
   F.append(tuple(reversed(range(off,off+sides))))
   for j in range(len(points)-1):
    for i in range(sides):
     a=off+j*sides;b=(i+1)%sides;F.append((a+i,a+b,a+b+sides,a+i+sides))
   F.append(tuple(range(off+(len(points)-1)*sides,off+len(points)*sides)))
  return mesh(n,V,F,[col]*len(F))
 def trace(n,q,w,col):
  return tube_batch(n,[(q,[w]*len(q))],col)
 # Main sloped rest. Top face ends in sink, continuous solid underside.
 rings=[rounded(0,0,.84,.473,.044,-.004),rounded(0,0,.84,.473,.044,.009),rounded(0,0,.817,.45,.039,slope),rounded(0,0,.743,.389,.03,lambda x,y:slope(x,y)+.003),rounded(0,0,.718,.364,.028,lambda x,y:slope(x,y)-.007)]
 loft('Panelled oak writing slope with recessed field',rings,0,[1,0,2,1,1])
 box('Inset fitted sea-green writing baize',0,0,.724,.373,lambda x,y:slope(x,y)-.010,aheight,4,.027)
 for j,x in enumerate((-.293,.293)):
  box(f'Cup-ended twin brass page catches {j+1}',x,-.167,.039,.067,lambda x,y:aheight(x,y)-.006,lambda x,y:aheight(x,y)+.018,2,.013)
 # Closed variable thickness vellum. Side walls expose the cut edge.
 F0=[];Vs=[];L=24
 for thickness in (0,-.0048):
  for j in range(L+1):
   v=j/L
   for i in range(L+1):
    u=i/L;x=-.245+.502*u+.0027*sin(31*v)*(2*u-1);y=-.172+.328*v+.0033*sin(22*u+1)*(2*v-1)
    Vs.append((x,y,paper(x,y)+thickness))
 Q=(L+1)**2
 for j in range(L):
  for i in range(L):
   a=j*(L+1)+i;f=(a,a+1,a+L+2,a+L+1);F0.extend((f,tuple(z+Q for z in f[::-1])))
 e=[i for i in range(L+1)]+[j*(L+1)+L for j in range(1,L+1)]+[L*(L+1)+i for i in range(L-1,-1,-1)]+[j*(L+1) for j in range(L-1,0,-1)]
 for a,b in zip(e,e[1:]+e[:1]):F0.append((a,a+Q,b+Q,b))
 mesh('Deckle-edged letter curling off the slope',Vs,F0,[5]*(2*L**2)+[6]*(4*L))
 scal=[-.146,-.12,-.094,-.068,-.042,-.016,.010,.036]
 lines=[]
 for j,y in enumerate(scal):
  for k in range(5+j%3):
   l=.035+r.uniform(.002,.017);x=-.2+.051*k+r.uniform(-.003,.003)
   qs=[(x+l*i/19,y+.0039*sin(i*.78+k)+.0021*cos(1.92*i+j)) for i in range(20)]
   lines.append(([(a,b,paper(a,b)+.0012) for a,b in qs],[.00128]*20))
 tube_batch('Hairline ink strokes on the half-written letter',lines,7,6)
 embell=[]
 for u,v,d in [(-.191,.088,.020),(.170,.090,.014)]:
  for i in range(3):
   h=.013*i
   ls=[(u+d*cos(tau*j/22),v+h+.007*sin(tau*j/22)) for j in range(23)]
   embell.append(([(x,y,paper(x,y)+.0018)for x,y in ls],[.00135]*23))
 tube_batch('Tidal flourishes on the vellum heading',embell,8,7)
 # Distinct ink pot: a hollow turned shell returning to its bottom, with ink below its lip.
 x,y=.528,.147
 oval('Hollow glazed inkwell, recessed lip',x,y,[(-.004,.066),(.006,.077),(.042,.079),(.073,.059),(.086,.041),(.099,.048),(.110,.048),(.110,.033),(.100,.032),(.089,.033),(.060,.041),(.022,.040)],3,1,[13,3,3,3,2,2,3,13,13,13,13,13])
 oval('Still dark ink below the open rim',x,y,[(.057,.040),(.063,.039),(.069,.036)],7)
 # Holder and feather: two brass forks, an actual tapered quill stem and a double-sided, notched vane.
 def stem(t):return (.603-.040*t+.036*t*t,-.236+.344*t,.037+.013*t+.032*t*t)
 for j,Y in enumerate((-.182,.020)):
  t=(Y+.236)/.344;X,_,Z=stem(t)
  box(f'Quill holder bronze shoe {j+1}',X,Y,.104,.049,-.003,.014,2,.014)
  tube_batch(f'Quill rest riser and fork {j+1}',[
   ([(X,Y,.011),(X,Y,Z-.012)],[.009,.0088]),
   ([(X-.040,Y,Z+.011),(X-.022,Y,Z-.009),(X,Y,Z-.011),(X+.024,Y,Z-.009),(X+.043,Y,Z+.011)],[.0068,.0078,.0085,.0078,.0068])],2,10)
 tube_batch('Tapered pale cut quill shaft',[([stem(j/37) for j in range(38)],[.0053-.0033*j/37 for j in range(38)])],10,10)
 trace('Ink-dark split nib',[stem(0),(.601,-.245,.034),(.597,-.258,.028)],.00245,12)
 N=46;V=[]
 for layer in (-1,1):
  for j in range(N+1):
   s=j/N;t=.357+.643*s;x,y,z=stem(t)
   w=(.004+.057*sin(pi*s)**.61)*(1-.20*max(0,cos(75*s))**10)
   for k in range(9):
    a=k/4-1;V.append((x+w*a*(.80 if a>0 else 1),y-.018*s*a*a,z+.018*(1-a*a)*sin(pi*s)+layer*.0016))
 Q=(N+1)*9;F=[]
 for j in range(N):
  for k in range(8):
   a=j*9+k;f=(a,a+1,a+10,a+9);F.extend((f,tuple(v+Q for v in f[::-1])))
 edge=[i for i in range(9)]+[j*9+8 for j in range(1,N+1)]+[9*N+i for i in range(7,-1,-1)]+[j*9 for j in range(N-1,0,-1)]
 for a,b in zip(edge,edge[1:]+edge[:1]):F.append((a,a+Q,b+Q,b))
 mesh('Notched cream feather vane with raised rachis',V,F,[10]*len(F))
 bb=[]
 for j in range(1,30):
  s=j/31;t=.357+.643*s;x,y,z=stem(t);w=.003+.048*sin(pi*s)**.61
  for k in (-1,1):
   bb.append(([(x,y,z+.018*sin(pi*s)+.0026),(x+k*w*.56,y+.006,z+.015*sin(pi*s)+.0027),(x+k*w*(.75 if k>0 else 1),y+.014,z+.011*sin(pi*s)+.0017)],[.0011,.00096,.00054]))
 tube_batch('Fine feather barb strokes',bb,11)
 # A separate seal and vermilion wax tucked behind the vellum.
 x,y=-.520,.123
 oval('Pier stamp and turned wave-horn handle',x,y,[(-.003,.046),(.010,.046),(.015,.041),(.028,.022),(.063,.017),(.083,.028),(.110,.031),(.120,.017),(.123,.006)],2,1,None)
 oval('Thumb-sized patinated glaze pot for sealing wax',-.523,-.022,[(-.003,.054),(.006,.057),(.043,.050),(.059,.045),(.063,.038),(.052,.033),(.013,.034)],3,.91,[13,3,3,3,13,13,13])
 oval('Oxblood wax waiting in the dish',-.522,-.021,[(.020,.030),(.032,.032),(.047,.033),(.049,.028)],9,.92)
def qa():
 old=[o for o in S.objects if not o.name.startswith(P)]
 obs=[o for o in S.objects if o.name.startswith(P)];assert len(obs)==20,len(obs)
 area=((20.60,22.21),(66.42,68.43),(28.83,30.08))
 desk=bvh([bpy.data.objects['S89 | guest study desk top']],area)
 H=bvh(obs,area)
 contacts=clear=0
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert bm.calc_volume(signed=True)>1.e-11 and all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  bm.free()
  for v in o.data.vertices:
   x,y,z=v.co
   assert 20.66<x<21.395 and 67.64<y<67.956 and 29.794<z<30.065,(o.name,x,y,z)
   d=desk((x,y,30.2),(0,0,-1),.55);assert d and abs(d[0][2]-29.8)<.004
   if z<29.8:contacts+=1
 for a,b,c,d in ((20.62,22.14,66.47,67.637),(20.60,20.65,67.64,68.39),(22.13,22.20,67.64,68.39),(21.423,22.16,67.71,68.39)):
  for i in range(21):
   for j in range(14):
    assert not H((a+(b-a)*i/20,c+(d-c)*j/13,30.1),(0,0,-1),1.3);clear+=1
 assert contacts>=170
 well=H(W(.528,.147,.25),(0,0,-1),.20);assert well and well[1]==P+'Still dark ink below the open rim',well
 qh=bvh([bpy.data.objects[P+'Tapered pale cut quill shaft']],area)
 for j,Y in enumerate((-.182,.020)):
  t=(Y+.236)/.344;X=.603-.040*t+.036*t*t
  fr=bvh([bpy.data.objects[P+f'Quill rest riser and fork {j+1}']],area)
  a=fr(W(X,Y,.2),(0,0,-1),.20);b=qh(W(X,Y,0),(0,0,1),.15)
  assert a and b and abs(a[0][2]-b[0][2])<.0035,(j,a,b)
 return dict(stage='S493',closed_stationery_meshes=len(obs),desk_contact_probes=contacts,clear_original_approach_and_margins=clear,ink_below_rim_mm=41,quill_bearings=2,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S493 Guest study writing slope and tide-letter']='Fitted slope in the old guest study, open ink pot, notched quill in bronze rests, deckled letter and seal on the existing desk.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
