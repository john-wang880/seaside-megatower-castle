"""S457 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S457 | '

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
from math import sin,cos,tau,pi
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((47.8,49.61),(55.19,57.30),(45.74,48.40))
old=[o for o in S.objects if not o.name.startswith(P)]
O=bvh(old,R)
Y,Z=56.25,47.584
def build():
 C=bpy.data.collections.new(P+'Upper suite | low-window basin alcove');S.collection.children.link(C)
 palette=(('Damp limestone backing',(.457,.426,.365)),('Eased shellstone shoulder',(.586,.537,.443)),('Dark glazed sea-green',(.228,.390,.349)),('Mist blue fired surface',(.356,.499,.475)),('Ivory hand-fired field',(.594,.548,.443)),('Bronze liner and pegs',(.579,.424,.222)),('Green patinated lip',(.236,.342,.273)),('Polished pale speculum bronze',(.541,.539,.474)),('Shadow-jointed grout',(.327,.345,.293)),('Oxblood accent',(.413,.240,.176)))
 M=[]
 for i,(n,c) in enumerate(palette):
  m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
  q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Metallic'].default_value=.96 if i==7 else .55 if i in (5,6) else .04;q.inputs['Roughness'].default_value=.105 if i==7 else .34 if i in (2,3,4,6) else .63;M.append(m)
 def solid(n,V,F,K):
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for f,i in zip(me.polygons,K):f.material_index=i
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
  o=bpy.data.objects.new(P+n,me);C.objects.link(o)
 def frame(n,L,K,close=False):
  V=sum(L,[]);N=len(L[0]);F=[];m=[]
  if not close:F.append(tuple(range(N)));m.append(K[0])
  for j in range(len(L) if close else len(L)-1):
   jj=(j+1)%len(L)
   for i in range(N):
    a=j*N+i;b=j*N+(i+1)%N;c=jj*N+(i+1)%N;d=jj*N+i;F.append((a,b,c,d));m.append(K[j%len(K)])
  if not close:F.append(tuple(range(len(V)-N,len(V))));m.append(K[-1])
  solid(n,V,F,m)
 def rect(a,b,c,d,e):return [(a+e,c),(b-e,c),(b,c+e),(b,d-e),(b-e,d),(a+e,d),(a,d-e),(a,c+e)]
 def tile(n,y,yy,z,zz,x,X,m,bevel=.006):
  A=rect(y,yy,z,zz,bevel);B=rect(y+.002,yy-.002,z+.002,zz-.002,bevel*.84)
  frame(n,[[(q,u,v) for u,v in H] for q,H in ((x,B),(x+.004,A),(X,A))],[m,m,m])
 def ell(X,y,z,a,b,t=0,N=100):
  return [(X,y+a*cos((i+t)*tau/N),z+b*sin((i+t)*tau/N)) for i in range(N)]
 tile('Continuous bonded splash bed',55.54,56.963,46.669,47.125,49.397,49.431,8,.020)
 tile('Lower wash shoulder',55.54,56.962,46.658,46.710,49.359,49.430,1,.012)
 tile('Eased drip cornice',55.532,56.968,47.117,47.166,49.342,49.431,1,.012)
 for j in range(5):
  h=46.711+j*.079
  for k in range(16):
   y=55.556+k*.087
   n=f'Splash tile {j+1}.{k+1:02d}'
   color=(2 if (k+j)%4<2 else 3) if j in (0,4) else (4 if j in (1,3) else 3 if k%2 else 2)
   tile(n,y,y+.083,h,h+.075,49.376 if j%2==0 else 49.378,49.422,color)
   if j==2:
    yc=y+.0415;zc=h+.0375;H=[(yc-.021,zc),(yc,zc-.026),(yc+.021,zc),(yc,zc+.026)]
    frame(f'Relieved glaze lozenge {k+1:02d}',[[(x,u,v) for u,v in H] for x in (49.370,49.379)],[7 if k%4==0 else 4,4])
 # Wall-keyed oval moldings are real open rings around an independently enclosed polished piece.
 frame('Oval carved shellstone shell',[ell(x,Y,Z,r,h) for x,r,h in ((49.425,.454,.397),(49.407,.462,.407),(49.366,.462,.407),(49.337,.435,.383),(49.335,.391,.346),(49.387,.388,.342),(49.425,.391,.345))],[0,0,1,1,1,0,0],True)
 frame('Patinated bronze inner liner',[ell(x,Y,Z,r,h) for x,r,h in ((49.350,.400,.356),(49.324,.402,.359),(49.318,.372,.333),(49.334,.363,.324),(49.377,.364,.326),(49.377,.396,.353))],[6,5,5,5,6,6],True)
 frame('Inset polished bronze looking surface',[ell(x,Y,Z,r,h) for x,r,h in ((49.365,.379,.333),(49.340,.379,.333),(49.336,.366,.324))],[6,7,7])
 # Recessed enamel petals follow the stone band, with an unbroken looking surface inside.
 for j in range(22):
  t=j*tau/22+.074;r=.423;h=.377;yc=Y+r*cos(t);zc=Z+h*sin(t)
  H=[]
  for k in range(8):
   a=k*tau/8;u=.024*cos(a);v=.016*sin(a)
   H.append((yc-u*sin(t)+v*cos(t),zc+u*cos(t)+v*sin(t)))
  frame(f'Glazed oval bezel petal {j+1:02d}',[[(q,u,v) for u,v in H] for q in (49.329,49.343)],[3 if j%4 else 2,3])
 for s in (-1,1):
  y=Y+s*.425;z=Z-.024
  H=rect(y-.026,y+.026,z-.040,z+.04,.014)
  frame('Side bronze locator boss',[[(x,u,v) for u,v in H] for x in (49.310,49.352)],[5,5])
def qa():
 V=[o for o in S.objects if o.name.startswith(P)];assert len(V)==126,len(V)
 for o in V:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>2e-7,o.name;b.free()
 T=bvh(V,R);edge=board=face=opening=front=0
 for y in (55.63,55.76,55.90,56.04,56.18,56.32,56.46,56.60,56.74,56.88):
  for z in (46.735,46.81,46.89,46.96,47.049,47.103):
   q=T((49.305,y,z),(1,0,0),.18);assert q and ('Splash tile' in q[1] or 'glaze lozenge' in q[1] or 'splash bed' in q[1]),q;board+=1
 for dy in (-.25,-.16,-.08,0,.08,.16,.25):
  for dz in (-.20,-.10,0,.10,.20):
   q=T((49.16,Y+dy,Z+dz),(1,0,0),.20);assert q and q[1].endswith('looking surface'),q;face+=1
 for j in range(12):
  a=tau*j/12;y=Y+.436*cos(a);z=Z+.382*sin(a)
  q=O((49.39,y,z),(1,0,0),.11);b=T((49.39,y,z),(1,0,0),.11)
  assert q and 'low window wall' in q[1] and b and 'shellstone' in b[1],(q,b);edge+=1
 for y in (55.92,56.08,56.24,56.40,56.56,56.72,56.90):
  for z in (48.16,48.22,48.31):
   assert not T((48.9,y,z),(1,0,0),.66),(y,z);opening+=1
 for y in (55.72,55.88,56.01,56.20,56.29,56.44,56.56,56.69,56.88):
  for z in (46.15,46.46,46.63,46.81,46.97,47.095):
   assert not T((48.25,y,z),(1,0,0),1.079),(y,z);front+=1
 return dict(stage='S457',closed_parts=len(V),wall_attachment_samples=edge,splash_samples=board,continuous_reflective_surface_samples=face,unchanged_window_section_probes=opening,unobstructed_basin_and_approach=front,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S457 upper washroom mirror']='Oval bronze looking glass in shellstone/enamel surround and a fired tile splashback fitted beneath the original high east light.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
