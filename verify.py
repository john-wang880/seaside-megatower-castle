import bpy,sys,json
from mathutils import Vector as V
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
mode,out=sys.argv[sys.argv.index('--')+1:]
def ray(x,y,z,dr=(0,0,-1),dist=2.4):
 ok,l,_,_,o,_=s.ray_cast(d,V((x,y,z)),V(dr),distance=dist)
 return (o.name, tuple(round(v,5) for v in l)) if ok else None
def grid(a,b,n):return [a+(b-a)*i/(n-1) for i in range(n)]
# The east two sills, and the route south of their niches, separate from the furniture zone.
cs=[28.5,37.5];seat=[];floor=[];wall=[];view=[];cubby=[];foot=[];head=[]
for c in cs:
 for x in grid(c-.88,c+.88,13):
  for y in grid(59.695,59.97,7):
   r=ray(x,y,42.05); assert r and ((39.995<=r[1][2]<=40.020) if mode=='base' else (r[0].startswith('S336 | Sea-blue fitted cushion') and 40.56<r[1][2]<40.601)),(x,y,r)
   seat.append(r)
 for x in grid(c-1.05,c+1.05,15):
  for y in grid(58.51,59.58,9):
   r=ray(x,y,42.15);assert r and abs(r[1][2]-40)<.025,(x,y,r)
   floor.append(r)
   # If the baseline had high geometry anywhere in this corridor, preserve it exactly.
   head.append(ray(x,y,r[1][2]+.042,(0,0,1),1.97))
 for x in grid(c-.9,c+.9,10):
  for z in grid(40.56,40.79,6):
   r=ray(x,60.13,z,(0,1,0),.44);assert r and (('north low wall' in r[0]) if mode=='base' else r[0].startswith(('S336 | Wall-following','S336 | Raised tidal','S336 | Bronze crest','S336 | Carved arm'))),(x,z,r)
   wall.append(r)
 for x in grid(c-.70,c+.70,9):
  for z in grid(41.29,42.25,7):
   if abs(x-c)<.08:continue
   r=ray(x,59.35,z,(0,1,0),4);assert not r or not r[0].startswith('S336 | '),(x,z,r)
   view.append(r)
 if mode=='new':
  for x in (c-.93,c,c+.93):
   r=ray(x,59.64,40.048,(0,1,0),.24);assert r and r[0].startswith('S336 | Shellstone ground shoe'),r
   foot.append(r)
  for x in (c-.68,c-.46,c-.24,c+.24,c+.46,c+.68):
   for z in (40.23,40.30,40.37):
    r=ray(x,59.589,z,(0,1,0),1.1);assert r and r[0].startswith('S336 | Recess dark timber back') and r[1][1]>60.24,(x,z,r)
    cubby.append(r)
json.dump(dict(seat=seat,floor=floor,wall=wall,view=view,head=head,foot=foot,cubby=cubby),open(out,'w'),ensure_ascii=False,sort_keys=True)
print('PASS',mode,len(seat),len(floor),len(wall),len(view))
