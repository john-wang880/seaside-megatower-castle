"""S446 meadow contour tools."""
import bpy,bmesh,sys,math,array,struct,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;P='S446 | '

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
out=Path(sys.argv[sys.argv.index('--')+1]);verify=sys.argv[-1]=='verify'
R=((-60.1,-56.51),(-64.55,-61.45),(14.30,17.08))
frames=[(-59.72,-64.06,1,'west south'),(-59.72,-61.96,-1,'west north'),(-56.775,-64.18,1,'east south'),(-56.775,-62.17,-1,'east north')]
def build():
 C=bpy.data.collections.new(P+'S111 harvest shelter | Draw-pegged wind knees');S.collection.children.link(C)
 M=[]
 for k,c,r in [('Oiled bronze oak',(.372,.226,.103),.64),('Cut oak edge',(.519,.341,.166),.73),('Weathered dark oak',(.284,.166,.077),.73),('Hammered iron',(.152,.194,.190),.43),('Verdigris bronze',(.239,.418,.345),.46)]:
  m=bpy.data.materials.new(P+k);m.diffuse_color=(*c,1);m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=r
  if k in ('Hammered iron','Verdigris bronze'):q.inputs['Metallic'].default_value=.67
  M.append(m)
 def mesh(n,V,F,K):
  me=bpy.data.meshes.new(P+n);me.from_pydata(V,[],F);me.update()
  for m in M:me.materials.append(m)
  for p,k in zip(me.polygons,K):p.material_index=k
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(P+n,me);C.objects.link(ob)
 def extrusion(n,profiles,d,mat):
  L=len(profiles[0]);V=sum(profiles,[]);F=[tuple(range(L))];K=[mat]
  for j in range(len(profiles)-1):
   for k in range(L):
    a=j*L+k;b=j*L+(k+1)%L;F.append((a,b,b+L,a+L));K.append(d(j,k))
  F.append(tuple(range(len(V)-L,len(V))));K.append(mat);mesh(n,V,F,K)
 # Joinery extends into the old upright and the underside of the existing eave timber.
 # The curved underside retains a broad walk-through with no intermediate support.
 contour=[(.057,16.398),(.151,16.456),(.245,16.539),(.365,16.617),(.477,16.678),(.590,16.717),(.746,16.746),(.800,16.795),(.805,16.940),(.665,16.943),(.500,16.871),(.352,16.802),(.241,16.742),(.150,16.685),(.057,16.599)]
 for f,(x,y,s,tag) in enumerate(frames):
  cy=sum(a for a,b in contour)/len(contour);cz=sum(b for a,b in contour)/len(contour)
  profiles=[[(x+w,y+s*(cy+(a-cy)*k),cz+(b-cz)*k) for a,b in contour] for w,k in [(-.061,.963),(-.048,1),(.048,1),(.061,.963)]]
  extrusion(tag+' | curved oak knee with eased exposed edges',profiles,lambda j,k:1 if j!=1 else (2 if k<9 else 0),0)
  # Through-pegs: one in the upright connection and one in the eave tenon.
  for j,(a,z,ra) in enumerate([(.071,16.521,.033),(.709,16.922,.031)],1):
   for sign in (-1,1):
    base=x+sign*(.091 if tag.startswith('west') else .090)
    profiles=[[(base+sign*t,y+s*a+r*math.cos(2*math.pi*k/16),z+r*math.sin(2*math.pi*k/16)) for k in range(16)] for t,r in [(-.008,ra*.90),(.001,ra),(.010,ra*.97),(.016,ra*.76)]]
    extrusion(tag+f' | bronze draw-peg washer {j}.{sign}',profiles,lambda a,b:3 if a==0 else 4,4)
    profiles=[[(base+sign*t,y+s*a+r*math.cos(2*math.pi*k/10),z+r*math.sin(2*math.pi*k/10)) for k in range(10)] for t,r in [(.007,ra*.49),(.022,ra*.47),(.027,ra*.36)]]
    extrusion(tag+f' | tapered dark pin end {j}.{sign}',profiles,lambda a,b:3,3)
def qa():
 V=[o for o in S.objects if o.name.startswith(P)]
 assert len(V)==36
 O=bvh([o for o in S.objects if o.name.startswith('S111 |')],R)
 T=bvh(V,R)
 connections=head=washers=opening=0
 for o in V:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>2e-6,o.name;bm.free()
 for x,y,s,tag in frames:
  for a,z,material in ((.069,16.52,'roof frame column'),(.722,16.916,'eave bearing beam')):
   for d in (-.009,0,.009):
    hit=O((x-.16,y+s*a,z+d),(1,0,0),.33);assert hit and material in hit[1],(x,y,z,hit)
    hit=T((x-.074,y+s*a,z+d),(1,0,0),.15);assert hit and 'curved oak' in hit[1],(x,y,z,hit)
    connections+=1
   for sign in (-1,1):
    hit=T((x+.14*sign,y+s*(.071 if material.startswith('roof') else .709),16.521 if material.startswith('roof') else 16.922),(-sign,0,0),.07)
    assert hit and 'tapered dark pin' in hit[1],(x,y,z,hit);washers+=1
  assert not T((x,y+s*1.02,16.20),(0,0,1),1.07);opening+=1
 for i in range(17):
  y=-64.36+i*.138
  for x in (-59.49,-59.38,-59.18,-58.90,-58.63,-58.35,-58.04,-57.68,-57.43,-57.19):
   assert not T((x,y,14.43),(0,0,1),2.025),(x,y);head+=1
 return dict(stage='S446',closed_models=len(V),connections_to_existing_post_and_beam=connections,pin_end_samples=washers,unobstructed_headers=opening,walk_and_work_clearance=head,old_mesh_digest=digest())
d=digest()
if not verify:build();bpy.context.view_layer.update()
w=qa();assert w['old_mesh_digest']==d
if not verify:
 S['S446 harvest roof wind knees']='Four curved oak knees connect original eastern and western columns to original eave beams, without new posts. Draw pegs and weathered bronze faces leave the sorting deck and west ramp unobstructed.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
out.with_suffix('.json').write_text(json.dumps(w,indent=2)+'\n')
