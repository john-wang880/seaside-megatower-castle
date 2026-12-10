import bpy,bmesh,math,random,json,sys,os,re
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];out=args[0]
xmin,xmax,ymin,ymax=map(float,args[1:])
terrain=[o for o in bpy.data.objects if 'western headland with solid rock shore' in o.name]
assert len(terrain)==1
def ground(x,y):
 h=[]
 for o in terrain:
  try: inv=o.matrix_world.inverted();hp,p,*_=o.ray_cast(inv@Vector((x,y,155)),inv.to_3x3()@Vector((0,0,-1)))
  except RuntimeError: continue
  if hp:h.append((o.matrix_world@p).z)
 return max(h,default=-100.)
def bounds(o):
 v=[o.matrix_world@Vector(t) for t in o.bound_box];return tuple((min(p[i] for p in v),max(p[i] for p in v)) for i in range(3))
a=[]; wide=[]; dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.context.scene.objects:
 if o.type not in ('MESH','CURVE') or o in terrain or not o.visible_get() or 'ocean' in o.name.lower(): continue
 b=bounds(o)
 if not (b[0][0]<xmax+6 and b[0][1]>xmin-6 and b[1][0]<ymax+6 and b[1][1]>ymin-6):continue
 if b[2][1]-b[2][0]<.2 and max(b[0][1]-b[0][0],b[1][1]-b[1][0])>70 and not re.search('path|stair|road|bridge',o.name,re.I):continue
 if b[2][1]<ground((max(xmin,b[0][0])+min(xmax,b[0][1]))/2,(max(ymin,b[1][0])+min(ymax,b[1][1]))/2)-3:continue
 if max(b[0][1]-b[0][0],b[1][1]-b[1][0])>10 and o.type=='MESH': wide.append((o,b,o.matrix_world.inverted()))
 else: a.append((o.name,b))
def dist(b,x,y):
 return math.hypot(max(b[0][0]-x,x-b[0][1],0),max(b[1][0]-y,y-b[1][1],0))
rng=random.Random(821276)
seeds=[]
for iy in range(12):
 for ix in range(12):
  x=xmin+(xmax-xmin)*(ix+.5)/12+rng.uniform(-1.1,1.1); y=ymin+(ymax-ymin)*(iy+.5)/12+rng.uniform(-1.1,1.1)
  seeds.append((rng.random(),x,y))
seeds.sort()
sites=[]
for _,x,y in seeds:
 z=ground(x,y)
 if z<10:continue
 delta=max(abs(z-ground(x+u,y+v)) for u,v in ((1,0),(-1,0),(0,1),(0,-1)))
 if delta>.76:continue
 clear=min((dist(b,x,y) for n,b in a),default=99)
 if clear<2.55:continue
 for o,b,inv in wide:
  if dist(b,x,y)>clear or b[2][1]<z-2 or b[2][0]>z+8: continue
  for oz in (.18,1.65,3.2,4.75,6.2):
   p=Vector((x,y,z+oz))
   try: hit,q,*_=o.closest_point_on_mesh(inv@p,depsgraph=dg)
   except RuntimeError:continue
   if hit:clear=min(clear, (o.matrix_world@q-p).length)
 if clear<2.55:continue
 if any(math.hypot(sx-x,sy-y)<3.45 for sx,sy,_,_ in sites):continue
 sites.append((x,y,z,clear))
 if len(sites)==22:break
assert len(sites)>=16,(len(sites),len(a),[n for n,b in a][:20])
sc=bpy.context.scene;coll=bpy.data.collections.new('S276 | North shelf rowan succession');sc.collection.children.link(coll)
mats=[]
for n,col in [('rowan silver bark',(.315,.287,.229)),('dark fork bark',(.21,.183,.132)),('young sage green',(.23,.33,.128)),('olive crown',(.16,.238,.084)),('dry sunlit amber',(.46,.222,.105)),('bronzed upper crown',(.37,.145,.075))]:
 m=bpy.data.materials.new('S276 | '+n);m.diffuse_color=(*col,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*col,1);mats.append(m)
def stem(bm,points,radii):
 rings=[]
 for i,(p,r) in enumerate(zip(points,radii)):
  d=points[min(i+1,len(points)-1)]-points[max(0,i-1)];u=d.cross(Vector((0,1,0))).normalized();v=d.normalized().cross(u)
  rings.append([bm.verts.new(p+r*(u*math.cos(j*math.tau/7)+v*math.sin(j*math.tau/7))) for j in range(7)])
 bm.faces.new(list(reversed(rings[0]))).material_index=1
 bm.faces.new(rings[-1]).material_index=1
 for i,(k,l) in enumerate(zip(rings,rings[1:])):
  for j in range(7):
   q=(j+1)%7
   bm.faces.new([k[j],k[q],l[q],l[j]]).material_index=(1 if (j+2*i)%11==0 else 0)
for i,(x,y,z,clear) in enumerate(sites):
 rr=random.Random(57100+i)
 bm=bmesh.new()
 height=rr.uniform(3.3,5.7);lean=rr.uniform(.18,.71)
 P=lambda a,b,c:Vector((a,b,c))
 stem(bm,[P(0,0,-.38),P(.01,0,.36),P(lean*.29,.02,height*.37),P(lean*.66,.035,height*.7),P(lean,.05,height*.93)],[height*.027,height*.023,height*.017,height*.011,.023])
 dry=4 if i%5 in (0,3) else 2
 for j in range(6):
  alpha=j*2.399+rr.uniform(-.3,.3);u,v=math.cos(alpha),math.sin(alpha)
  frac=.43+j*.081
  l=rr.uniform(.58,1.2)*(1.07-.034*j)*min(height/5,1.07)
  root=P(lean*frac,.035,height*frac)
  end=root+P(l*u+lean*.16,l*v,height*rr.uniform(.13,.2))
  stem(bm,[root,root.lerp(end,.48)+P(0,0,-.095),end],[.058,.04,.019])
  center=end+P(.14*u,.14*v,.18)
  crown=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)['verts']
  for ve in crown:
   c=ve.co.copy();s=rr.uniform(.82,1.15)
   ve.co=center+P(c.x*( .71-j*.028)*s,c.y*( .66-j*.021)*s,c.z*.99*s)
  cf={f for ve in crown for f in ve.link_faces}
  for f in cf: f.material_index=dry+(1 if f.calc_center_median().z>center.z+.18 else 0)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 mesh=bpy.data.meshes.new('S276 rowan ensemble '+str(i+1));bm.to_mesh(mesh);bm.free();o=bpy.data.objects.new(f'S276 | Sheltered rowan {i+1:02}',mesh);o.location=(x,y,z);coll.objects.link(o)
 for m in mats:mesh.materials.append(m)
qa={'parent':'S275','site_box':[xmin,xmax,ymin,ymax],'trees':len(sites),'minimum_old_geometry_clearance_to_trunk':round(min(s[3] for s in sites),3),'minimum_root_spacing':round(min(math.hypot(x-u,y-v) for i,(x,y,*_) in enumerate(sites) for u,v,*_ in sites[:i]),3),'older_objects_untouched':len(bpy.data.objects)-len(sites),'sites':sites}
with open(os.path.join(out,'qa.json'),'w') as f:json.dump(qa,f,indent=2)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'candidate.blend'))
