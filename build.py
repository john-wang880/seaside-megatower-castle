"""S527 coast geometry."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S527 | '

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
from math import sin,cos,pi, radians
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);verify='verify' in args
R=((33.66,40.3),(57.32,63.21),(45.76,49.23))
old=[o for o in S.objects if not o.name.startswith(P)]
E=bvh(old,R)
zones=[(37.662,38.938)]
KEY=['S527 left leaf angle','S527 right leaf angle']
yp=62.875
palette=[('Oiled honey oak stiles',(.425,.258,.129),.72),('Tide-dark oak boards',(.249,.231,.166),.8),('Sea-pine blue green',(.182,.304,.275),.76),('Pale angled oak moulding',(.52,.355,.198),.69),('Aged bronze pintle',(.308,.201,.102),.54),('Forge shadow',(.166,.157,.125),.57),('Clear amber grain',(.36,.233,.122),.75)]
def build():
 C=bpy.data.collections.new(P+'North watch-room | paired shutters');S.collection.children.link(C)
 M=[]
 for name,c,r in palette:
  m=bpy.data.materials.new(P+name);m.diffuse_color=(*c,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
  if name.startswith(('Aged bronze','Forge')):bs.inputs['Metallic'].default_value=.64
  M.append(m)
 def obj(n,V,F,k,parent=None):
  name=P+n;m=bpy.data.meshes.new(name);m.from_pydata(V,[],F);m.materials.append(M[k])
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(name,m);C.objects.link(o);o.parent=parent;return o
 def slab(n,x0,x1,y0,y1,z0,z1,k,parent=None,ch=.006):
  x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));v=[]
  for z,c in [(z0,ch),(z0+ch,0),(z1-ch,0),(z1,ch)]:
   v.extend([(x0+c,y0+c,z),(x1-c,y0+c,z),(x1-c,y1-c,z),(x0+c,y1-c,z)])
  f=[(3,2,1,0)]+[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for i in (0,4,8) for j in range(4)]+[(12,13,14,15)]
  obj(n,v,f,k,parent)
 def barrel(n,x,y,a,b,r,k):
  nseg=16
  v=[(x+r*cos(i*2*pi/nseg),y+r*sin(i*2*pi/nseg),z) for z in (a,b) for i in range(nseg)]
  f=[tuple(reversed(range(nseg)))]+[(i,(i+1)%nseg,(i+1)%nseg+nseg,i+nseg) for i in range(nseg)]+[tuple(range(nseg,2*nseg))]
  obj(n,v,f,k)
 def pulls(n,x,y,z,parent):
  V=[];F=[];a=24;b=8
  for i in range(a):
   t=2*pi*i/a
   for j in range(b):
    s=2*pi*j/b;rad=.038+.007*cos(s)
    V.append((x+rad*cos(t),y+.007*sin(s),z+rad*sin(t)))
  F=[(i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+(j+1)%b,i*b+(j+1)%b) for i in range(a) for j in range(b)]
  obj(n,V,F,4,parent)
 for bay,(a,b) in enumerate(zones):
  for j,x in enumerate((a,b)):
   S[KEY[j]]=87.0;S.id_properties_ui(KEY[j]).update(min=0,max=87,soft_min=0,soft_max=87,description='0 closes this leaf; 87 parks it inside the deep window reveal.')
   s=1 if j==0 else -1;n='East window'+(' left leaf' if j==0 else ' right leaf')
   way=bpy.data.objects.new(P+n+' hinge axis',None);C.objects.link(way);way.location=(x,yp,0);way.empty_display_size=.08
   fc=way.driver_add('rotation_euler',2);d=fc.driver;d.type='SCRIPTED';v=d.variables.new();v.name='degrees';v.type='SINGLE_PROP';v.targets[0].id_type='SCENE';v.targets[0].id=S;v.targets[0].data_path='["'+KEY[j]+'"]'
   d.expression=f'{-s}*min(87.0,max(0.0,degrees))*0.017453292519943295'
   L=(b-a)*.5-.014
   def leaf(label,u0,u1,y0,y1,z0,z1,k,ch=.006):slab(n+' '+label,s*u0,s*u1,y0,y1,z0,z1,k,way,ch)
   leaf('joined core',.012,L,-.017,.017,46.875,48.907,1)
   leaf('heel stile',.012,.084,-.035,.034,46.875,48.913,0)
   leaf('meeting stile',L-.076,L,-.035,.034,46.875,48.913,0)
   for i,(za,zb) in enumerate([(46.875,46.971),(47.820,47.920),(48.806,48.913)]):
    leaf('bearing rail '+str(i),.077,L-.071,-.040,.036,za,zb,0)
   skinny=(L-.16)/5
   for k in range(5):
    for m,(za,zb) in enumerate([(46.977,47.816),(47.925,48.800)]):
     t=.081+k*skinny
     leaf(f'raised board {m}-{k}',t+.001,t+skinny-.001,-.029,.018,za,zb,(2,1,2,6,1)[(k+m+j+bay)%5],.003)
   for zz in [47.001,47.792,47.949,48.777]:
    leaf('fine oak bead '+str(zz),.083,L-.078,-.037,-.029,zz,zz+.016,3,.002)
   for h,z in enumerate((47.102,47.887,48.663)):
    off=-s*.023
    slab(n+f' wall anchor {h}',x+off-s*.077,x+off,yp-.028,yp+.045,z-.047,z+.047,5,ch=.004)
    barrel(n+f' centered hinge pin {h}',x,yp,z-.043,z+.043,.023,4)
    leaf(f' straphinge {h}',.020,L*.51,.018,.035,z-.017,z+.017,4,.002)
   leaf('pull plate',L-.105,L-.036,-.048,-.032,47.879,47.979,4,.003)
   pulls(n+' recessed bronze pull',s*(L-.068),-.054,47.927,way)
def qa():
 obs=[o for o in S.objects if o.name.startswith(P)];m=[o for o in obs if o.type=='MESH'];p=[o for o in obs if o.type=='EMPTY']
 assert len(p)==2 and len(m)==62,(len(p),len(m))
 for o in m:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
 def setpos(a,b):
  S[KEY[0]]=float(a);S[KEY[1]]=float(b);S.update_tag();bpy.context.view_layer.update()
 swept=space=view=closure=movement=0
 for j,(a,b) in enumerate(zones):
  for i in range(24):
   y=62.10+i*.0365
   for k in range(26):
    z=46.852+k*.083
    s=E((a-.039,y,z),(1,0,0),(b-a)+.078)
    assert not s,(j,y,z,s)
    space+=1
 for aa in range(0,88,3):
  for i,j in [(aa,87-aa)]:
   setpos(i,j)
   for o in m:
    a,b=zones[0]
    if not o.parent:continue
    for v in o.data.vertices:
     x,y,z=o.matrix_world@v.co
     assert a-.044<x<b+.044 and 62.091<y<62.943 and 46.86<z<48.924,(o.name,aa,x,y,z)
     swept+=1
 for angles in [(0,0),(87,87),(0,87),(87,0)]:
  setpos(*angles);H=bvh(m,R)
  for n,(a,b) in enumerate(zones):
   for k in range(20):
    u=(k+.52)/20;x=a+(.09+(b-a-.18)*u)
    for j in range(23):
     z=46.93+j*.086
     h=H((x,62.02,z),(0,1,0),.96)
     if angles[int(x>(a+b)*.5)]:
      assert not h,(angles,n,x,z,h)
      v=E((x,60.53,z),(0,1,0),2.45);assert not v,(x,z,v)
      view+=1
     elif abs(x-(a+b)*.5)>.020:
      assert h,(angles,n,x,z);closure+=1
  movement+=1
 setpos(87,87)
 H=bvh(m,R)
 for i in range(48):
  x=33.99+i*.123
  for j in range(12):
   z=45.91+j*.176
   assert not H((x,57.81,z),(0,1,0),2.48)
   space+=1
 return dict(stage='S527',closed_meshes=len(m),driven_pivots=len(p),sweep_vertex_samples=swept,old_reveal_and_room_clearance_samples=space,open_sight_rays=view,closed_coverage_rays=closure,independent_state_tests=movement,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S527 Watch room reveal joinery']='Two independently adjustable leaves in the eastern north window tunnel; fully open by default. The older western window shutters are unchanged. No simulated lock or weather rating.'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
