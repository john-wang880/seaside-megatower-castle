"""S469 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S469 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
old=[o for o in S.objects if not o.name.startswith(P)]
R=((17.84,24.03),(54.3,56.),(28.76,30.9))
G=bvh([o for o in old if o.name=='S89 | north wing continuous floor'],R)
C=None;M=[]
L=18.18;H=23.74;Y=55.15;W=.617
def mat(n,c,rough=.72,metal=0):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
 f=m.node_tree;bs=f.nodes.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 n=f.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=24;n.inputs['Detail'].default_value=2
 tc=f.nodes.new('ShaderNodeTexCoord');f.links.new(tc.outputs['Object'],n.inputs['Vector'])
 r=f.nodes.new('ShaderNodeValToRGB')
 for a,k,t in zip(r.color_ramp.elements,(.82,1.12),(.12,.87)):a.position=t;a.color=(*(x*k for x in c),1)
 f.links.new(n.outputs['Fac'],r.inputs['Fac']);f.links.new(r.outputs[0],bs.inputs['Base Color'])
 return m
def assembled(n,polys,top=29.010,bottom=28.979,shrink=.995):
 v=[];f=[];inds=[]
 for q,k in polys:
  N=len(q);i=len(v)
  mx=sum(x for x,y in q)/N;my=sum(y for x,y in q)/N
  w=[(mx+(x-mx)*shrink,my+(y-my)*shrink) for x,y in q]
  v.extend([(x,y,z) for z in (bottom,top) for x,y in w])
  f.extend([tuple(range(i+N-1,i-1,-1)),tuple(range(i+N,i+2*N))])
  f.extend((i+j,i+(j+1)%N,i+N+(j+1)%N,i+N+j) for j in range(N))
  inds.extend([k]*(N+2))
 m=bpy.data.meshes.new(P+n);m.from_pydata(v,[],f)
 for q in M:m.materials.append(q)
 for p,k in zip(m.polygons,inds):p.material_index=k
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=bpy.data.objects.new(P+n,m);C.objects.link(o);o['closed_cells']=len(polys);return o
def rect(x0,x1,y0,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def clip(x0,x1,y0,y1,c):return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
def bands(inner,outer,keys):
 N=len(inner);return [([outer[i],outer[(i+1)%N],inner[(i+1)%N],inner[i]],keys[i%len(keys)]) for i in range(N)]
def build():
 global C,M
 C=bpy.data.collections.new(P+'Private crosshall | bedding and tidal bearings');S.collection.children.link(C)
 M=[mat('Dark mortar beneath the joints',(.159,.169,.155)),
    mat('Muted ocean slate',(.233,.305,.308)),mat('Darker smoke slate',(.167,.220,.233)),
    mat('Sea-green inlay',(.111,.333,.316),.58),mat('Pale shellstone',(.624,.546,.398),.72),
    mat('Ironwashed limestone',(.390,.378,.298)),mat('Satin bronze line',(.462,.274,.093),.43,.52)]
 outer=clip(L,H,Y-W,Y+W,.115);sill=clip(L+.087,H-.087,Y-W+.087,Y+W-.087,.076)
 field=clip(L+.125,H-.125,Y-W+.125,Y+W-.125,.059)
 assembled('Continuous low-profile floor bed',[(outer,0)],29.002,28.971,1)
 assembled('Cut-back beveled-edge border stone',bands(sill,outer,(5,4,5,4)),29.008)
 assembled('Dark inner rim and continuous soft bronze seam',bands(field,sill,(2,6,2,6)),29.009)
 a,b=L+.125,H-.125;v=.492
 # Terminal shoulders follow the actual clipped field boundary.
 F=[([(a,Y-v+.059),(a+.059,Y-v),(a+.15,Y-v),(a+.15,Y+v),(a+.059,Y+v),(a,Y+v-.059)],2),
    ([(b-.15,Y-v),(b-.059,Y-v),(b,Y-v+.059),(b,Y+v-.059),(b-.059,Y+v),(b-.15,Y+v)],2)]
 assembled('Stone end shoulders',F)
 step=(b-a-.30)/5
 for i in range(5):
  x=a+.15+i*step;X=x+step/2;l=step/2
  # Eight sectors resolve into a centered tidal-lozenge, not raised hardware.
  outer=[(x,Y),(x,Y-v),(X,Y-v),(x+step,Y-v),(x+step,Y),(x+step,Y+v),(X,Y+v),(x,Y+v)]
  def diamond(s):
   return [(X-l*s,Y),(X-l*.42*s,Y-v*.58*s),(X,Y-v*s),(X+l*.42*s,Y-v*.58*s),
           (X+l*s,Y),(X+l*.42*s,Y+v*.58*s),(X,Y+v*s),(X-l*.42*s,Y+v*.58*s)]
  d=diamond(.91 if i%2==0 else .82);e=diamond(.72 if i%2==0 else .66);g=diamond(.55 if i%2==0 else .5)
  panel=bands(d,outer,(1,2,1,2,1,2,1,2))+bands(e,d,(4,5,4,5,4,5,4,5))+bands(g,e,(3,3,3,3,3,3,3,3))
  panel.extend(([(X,Y),g[j],g[(j+1)%8]],(6 if i==2 and j in (1,2,5,6) else (1 if j%2 else 2))) for j in range(8))
  assembled('Tessellated tidal compass panel %02d'%(i+1),panel)
def qa():
 objs=[o for o in S.objects if o.name.startswith(P)];assert len(objs)==9,len(objs)
 n=bvh(objs,R);contacts=0
 for o in objs:
  b=bmesh.new();b.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous for e in b.edges) and b.calc_volume(signed=True)>1e-6,o.name
  for p in b.faces:
   if p.normal.z<-.95:
    x,y,z=p.calc_center_median()
    q=G((x,y,29.1),(0,0,-1),.18)
    assert q and abs(q[0][2]-29)<.0001 and z<29,o.name;contacts+=1
  b.free()
  for v in o.data.vertices:
   x,y,z=v.co
   assert L-.00005<=x<=H+.00005 and Y-W-.00005<=y<=Y+W+.00005 and 28.9709<=z<=29.0101,(o.name,tuple(v.co))
 route=0;entries=0;floor=0
 for i in range(117):
  x=17.79+i*.054
  for j in range(26):
   y=54.36+j*.063
   assert not n((x,y,30.9),(0,0,-1),1.88),(x,y);route+=1
   if L+.14<x<H-.14 and abs(y-Y)<W-.13:
    q=n((x,y,29.1),(0,0,-1),.103)
    assert q and 29.001<q[0][2]<29.0101,(x,y,q);floor+=1
 for i in range(126):
  x=18.0+i*.049
  for y in (54.0,54.12,54.24,54.43,55.87,56.02,56.17,56.3):
   assert not n((x,y,29.3),(0,0,-1),.4),(x,y);entries+=1
 return dict(stage='S469',length_m=5.56,width_m=1.234,top_above_unchanged_floor_mm=10,compass_panels=5,closed_tessera_and_border_cells=contacts,
  unchanged_walking_clearance_samples=route,unchanged_threshold_samples=entries,continuous_bedded_field_probes=floor,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert q['old_mesh_digest']==d
if not verify:
 S['S469 Private crosshall bedding']='A quiet slate and shell floor field sets five tidal bearings into the route beside the guest room, with a 10 mm maximum profile and no change to the door approaches.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
