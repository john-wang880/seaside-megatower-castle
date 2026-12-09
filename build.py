import bpy, bmesh, sys, json, hashlib
from pathlib import Path
from mathutils import Vector
P=Path(__file__).parent
S=bpy.context.scene
PREFIX='S255 | '
centers=(28.5,33.0,37.5)
def deps(): return bpy.context.evaluated_depsgraph_get()
def hit(d,p,v,L):
 b,x,n,i,o,m=S.ray_cast(d,Vector(p),Vector(v),distance=L)
 return (o.name if b else '',tuple(round(q,5) for q in x) if b else ())
def fingerprint():
 H=hashlib.sha256()
 for o in sorted((o for o in S.objects if not o.name.startswith(PREFIX)),key=lambda x:x.name):
  H.update(repr((o.name,o.type,o.data.name if o.data else None,tuple(tuple(m) for m in o.matrix_world))).encode())
 return H.hexdigest()
def general():
 d=deps()
 floor=[hit(d,(25.8+j*.145,y,40.5),(0,0,-1),.8) for j in range(112) for y in (58.5,59.0,59.45)]
 assert all(x[0] for x in floor)
 assert all(abs(x[1][2]-40)<.02 for x in floor)
 eyes=[hit(d,(x+dx,59.75,40+h),(0,1,0),3.6) for x in centers for dx in (-.48,-.29,.48) for h in (1.4,1.58,1.72)]
 assert all('pane' in t[0] and 'clear' in t[0] for t in eyes),eyes
 route=[hit(d,(26.26,y,z),(1,0,0),13.55) for y in (58.5,58.85,59.15,59.45) for z in (40.35,41.22,42.02)]
 return dict(fingerprint=fingerprint(),floor=floor,eyes=eyes,route=route)
def mat(name,rgb,metal,rough):
 m=bpy.data.materials.new(PREFIX+name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
def mesh(name,v,f,m,c):
 d=bpy.data.meshes.new(PREFIX+name);d.from_pydata(v,[],f);d.update()
 o=bpy.data.objects.new(PREFIX+name,d);c.objects.link(o);d.materials.append(m)
 return o
def profile(name,x,y,levels,m,c,n=16):
 from math import sin,cos,tau
 v=[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for z,r in levels for i in range(n)]
 f=[tuple(reversed(range(n)))];f += [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(levels)-1) for i in range(n)]
 f.append(tuple((len(levels)-1)*n+i for i in range(n)))
 return mesh(name,v,f,m,c)
def beam(name,x0,x1,y,z,m,c):
 sec=[(-.027,-.03),(.027,-.03),(.042,-.017),(.042,.018),(.027,.03),(-.027,.03),(-.042,.018),(-.042,-.017)]
 v=[(x,y+dy,z+dz) for x in (x0,x1) for dy,dz in sec]
 f=[tuple(reversed(range(8))),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
 return mesh(name,v,f,m,c)
def qa():
 d=deps()
 pass_hits=[]
 # Intermediate gaps preserve the high-level opening; seated viewpoints maintain an upper sightline.
 for x in centers:
  for i in range(9):
   q=x+(i-4)*.22
   for z in (41.085,41.17):
    r=hit(d,(q,60.21,z),(0,1,0),.30);assert r[0].startswith(PREFIX),r
    pass_hits.append(r[0])
  for dx in (-.77,-.33,.11,.55,.77):
   r=hit(d,(x+dx,60.21,41.248),(0,1,0),.30)
   assert 'sea-rail' in r[0],r;pass_hits.append(r[0])
 valid=[o for o in S.objects if o.name.startswith(PREFIX)]
 assert len(valid)==30
 for o in valid:
  bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume())>1e-7,o.name
  bm.free()
 return {'solids':len(valid),'rail_hits':len(pass_hits)}
if '--verify' in sys.argv:
 x=json.loads((P/'qa.json').read_text())
 for key,v in qa().items():assert x[key]==v
 g=general()
 assert x['existing_geometry_stamp']==g['fingerprint']
 print('S255_FRESH_REOPEN',qa())
else:
 pre=general()
 c=bpy.data.collections.new(PREFIX+'North sea gallery sill guards'); S.collection.children.link(c)
 dark=mat('Sea-aged bronze',(.195,.095,.041),.75,.33)
 warm=mat('Polished hand contact',(.47,.255,.085),.69,.26)
 for j,x in enumerate(centers,1):
  for i in range(9):
   p=x+(i-4)*.22
   profile(f'Bay {j} sill-rooted baluster {i+1:02}',p,60.385,[(41.015,.043),(41.04,.044),(41.055,.035),(41.078,.024),(41.145,.019),(41.18,.029),(41.225,.029),(41.245,.029)],dark,c)
  beam(f'Bay {j} shaped sea-rail',x-.93,x+.93,60.385,41.248,warm,c)
 bpy.context.view_layer.update()
 after=general()
 assert pre==after,[k for k in pre if pre[k]!=after[k]]
 y=qa();y.update(existing_geometry_stamp=pre['fingerprint'],floor_probes=len(pre['floor']),window_sightline_probes=len(pre['eyes']),passage_probes=len(pre['route']),cornice_and_old_placements_unchanged=True)
 (P/'qa.json').write_text(json.dumps(y,indent=2)+'\n')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'candidate.blend'),compress=True)
 print('S255_BUILT',y)
