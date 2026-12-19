"""S475 paired copper eaves of the eastern covered court."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S475 | '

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
from mathutils.geometry import tessellate_polygon
o=Path(sys.argv[sys.argv.index('--')+1]);verify='verify' in sys.argv
R=((78.03,83.45),(27.35,39.49),(28.2,33.7))
F=bvh([ob for ob in S.objects if ob.name.startswith('S180 | Battened weather fascia')],R)
X=((78.525,-1),(82.955,1));south=27.51;north=39.384
L=north-south
def rz(y):return 31.982+.063*(y-south)/L
def cu(y):return .151+.059*max(0,(27.82-y)/.31)**2
def width(y):return .144+.019*max(0,(27.82-y)/.31)
def arc(y,th,d=0):
 return cu(y)+(width(y)+d)*cos(th),rz(y)+(.128+d)*sin(th)
def xval(i,s):return X[i][0]+X[i][1]*s
def mat(n,c,rough):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True
 f=m.node_tree;sh=f.nodes.get('Principled BSDF');sh.inputs['Roughness'].default_value=rough;sh.inputs['Metallic'].default_value=.66
 noise=f.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=14
 tc=f.nodes.new('ShaderNodeTexCoord');f.links.new(tc.outputs['Object'],noise.inputs['Vector'])
 ramp=f.nodes.new('ShaderNodeValToRGB')
 for e,q,k in zip(ramp.color_ramp.elements,(.14,.86),(.68,1.25)):e.position=q;e.color=(*(a*k for a in c),1)
 f.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);f.links.new(ramp.outputs[0],sh.inputs['Base Color'])
 return m
def build():
 C=bpy.data.collections.new(P+'Eastern covered court | paired hung eaves');S.collection.children.link(C)
 M=[mat('Weathered dark copper',(.264,.252,.179),.53),mat('Pale folded copper apron',(.369,.327,.207),.48),mat('Blue-green patina outside lip',(.167,.306,.275),.56),mat('Chased bronze straps',(.353,.211,.132),.46),mat('Burnished copper rivets',(.534,.319,.180),.42)]
 def shell(i,n,sections,mats):
  name=P+('West ' if i==0 else 'East ')+n
  V=[(xval(i,s),y,z) for y,p in sections for s,z in p]
  l=len(sections[0][1]);assert all(len(p)==l for _,p in sections)
  faces=[];ids=[]
  for k in range(len(sections)-1):
   for j in range(l):
    a=k*l+j;b=k*l+(j+1)%l
    faces.append((a,b,b+l,a+l));ids.append(mats[j] if isinstance(mats,list) else mats)
  # Tessellate the two concave end sections, keeping the section vertices shared.
  for k in (0,len(sections)-1):
   v=[Vector(t) for t in V[k*l:(k+1)*l]]
   ix={tuple(x):k*l+j for j,x in enumerate(v)}
   for tri in tessellate_polygon([v]):
    faces.append(tuple(k*l+x if isinstance(x,int) else ix[tuple(x)] for x in tri));ids.append(mats[0] if isinstance(mats,list) else mats)
  me=bpy.data.meshes.new(name);me.from_pydata(V,[],faces)
  for m in M:me.materials.append(m)
  for p,m in zip(me.polygons,ids):p.material_index=m
  b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(me);b.free()
  ob=bpy.data.objects.new(name,me);C.objects.link(ob)
 def u(y,s=0,t=.011):
  a=[pi+pi*j/20 for j in range(21)]
  return [arc(y,v,s) for v in a]+[arc(y,v,s-t) for v in reversed(a)]
 def apron(y):
  return [(-.091,32.105),(-.006,32.099),(.055,32.074),(.070,32.061),(.069,32.051),(.055,32.048),(.054,32.063),(-.012,32.085),(-.091,32.094)]
 def bead(y):
  a,b=arc(y,2*pi);return [(a+.015*cos(k*pi/6),b+.015*sin(k*pi/6)) for k in range(12)]
 def cap(y):
  return [arc(y,pi+pi*j/20,-.005) for j in range(21)]+[(cu(y),rz(y)-.003)]
 def rect(s,S,z,Z):return [(s,z),(S,z),(S,Z),(s,Z)]
 for i in range(2):
  ys=(south,27.58,27.66,27.73,27.81,28.0,29.3,32.6,36.4,39.0,north)
  shell(i,'open hemmed copper trough',[(y,u(y)) for y in ys],[2]*20+[3]+[0]*20+[1])
  shell(i,'rolled outer lip',[(y,bead(y)) for y in ys],2)
  shell(i,'fixed apron lead-in',[(y,apron(y)) for y in (27.80,39.34)],1)
  shell(i,'sealed high north end',[(y,cap(y)) for y in (39.357,39.381)],0)
  for j,y in enumerate((28.23,29.52,30.89,32.23,33.62,35.01,36.34,37.65,38.52)):
   a,b=y-.027,y+.027
   shell(i,f'wrap strap {j+1}',[(p,u(p,.007,.011)) for p in (a,b)],3)
   z=31.943
   shell(i,f'fixed fascia shoe {j+1}',[(p,rect(-.015,.021,z-.023,z+.075)) for p in (y-.048,y+.048)],3)
   for k,h in enumerate((31.952,32.004)):
    ring=lambda f,z:[(.022+f*cos(j*pi/4),z+f*sin(j*pi/4)) for j in range(8)]
    shell(i,f'fastener {j+1}.{k+1}',[(y-.009,ring(.009,h)),(y,ring(.013,h)),(y+.009,ring(.009,h))],4)
def qa():
 b=[a for a in S.objects if a.name.startswith(P)];assert len(b)==80,len(b)
 for ob in b:
  b0=bmesh.new();b0.from_mesh(ob.data);assert all(e.is_manifold and e.is_contiguous for e in b0.edges) and b0.calc_volume(signed=True)>2e-8,ob.name;b0.free()
  for v in ob.data.vertices:
   x,y,z=v.co;assert 78.11<x<83.37 and 27.49<y<39.40 and 31.82<z<32.12 and (x<78.64 or x>82.84),(x,y,z)
 T=bvh(b,R);f=0;crest=0;clear=0;drop=[]
 for i,(x,n) in enumerate(X):
  g=bvh([a for a in b if 'open hemmed copper trough' in a.name and ('West ' if i==0 else 'East ') in a.name],R)
  last=None
  for k in range(121):
   y=27.53+k*(39.28-27.53)/120
   y0=max(27.815,min(y,39.325))
   hit=g((xval(i,cu(y)),y,32.17),(0,0,-1),.43)
   assert hit and abs(hit[0][2]-(rz(y)-.117))<.006,hit
   z=hit[0][2]
   if last is not None:assert z>last+.0002,(i,k,z,last)
   else:first=z
   last=z
   s=.061; a=T((xval(i,s),y0,32.24),(0,0,-1),.35)
   v=F((xval(i,-.045),y0,32.24),(0,0,-1),.34)
   assert a and v and 'apron' in a[1] and a[0][2]<v[0][2] and a[0][2]>rz(y0),(a,v);crest+=1
   for sx in (78.81,79.16,79.69,80.34,81.17,81.99,82.61):
    assert not T((sx,y,33),(0,0,-1),4);clear+=1
  drop.append(round(last-first,5))
  shoe=bvh([u for u in b if 'fixed fascia shoe' in u.name],R)
  for y in (28.23,29.52,30.89,32.23,33.62,35.01,36.34,37.65,38.52):
   h=F((xval(i,.25),y,31.97),(-n,0,0),.30)
   a=shoe((xval(i,.1),y,31.97),(-n,0,0),.2);q=shoe((xval(i,-.04),y,31.97),(n,0,0),.06)
   assert h and a and q and abs(h[0][0]-x)<.001 and n*(a[0][0]-x)>.018 and n*(q[0][0]-x)<-.012,(h,a,q);f+=1
 return dict(stage='S475',lined_eaves=2,copper_parts=len(b),length_per_side_m=round(L,3),southward_invert_drop_m=drop,apron_drip_probes=crest,fascia_shoe_bearings=f,clear_aisle_probes=clear,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
q=qa();assert d==q['old_mesh_digest']
if not verify:
 S['S475 East court weather eaves']='Paired patinated copper eaves with high closed north heads and open flared south ends on the S180 court roof. These are static architectural details, not a plumbing simulation.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(o),compress=True)
o.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n')
