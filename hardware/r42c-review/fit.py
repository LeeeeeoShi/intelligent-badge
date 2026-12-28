from production import *
from math import pi,cos,sin,atan2,hypot,degrees,tan
import numpy as np,struct
d=get('Pro21_c50');origin=(99.68,100)
def pos(k):return d['fp'][k][1:3]
def disc(pt,r):return sh.Point(pt).buffer(r,quad_segs=96)
def key(r,w,h,t=0):return translate(rotate(sh.box(r-w/2,t-h/2,r+w/2,t+h/2),a,origin=(0,0)),*origin)
def rect(k,w,h):return translate(sh.box(-w/2,-h/2,w/2,h/2),*pos(k))
ko=next(geom(g)for k,n,g,l in d['ko']if k=='U1')
a=degrees(atan2(pos('SW1')[1]-100,pos('SW1')[0]-99.68))
axis=np.asarray(pos('ENC1'));phi=np.arange(192)*2*pi/192
knurl=np.where(np.isin(np.arange(192)%4,[1,2]),5.6,5.44)
wheel=sh.Polygon(axis+knurl[:,None]*np.c_[np.cos(phi),np.sin(phi)])
theta=np.arange(6)*pi/3+math.radians(16)
shaft=sh.Polygon(axis+1.67/math.sqrt(3)*np.c_[np.cos(theta),np.sin(theta)])
sweep=disc(pos('ENC1'),5.85)
cap=key(29.925,1.25,8);rod=key(28.825,1.15,1.2)
pushed=key(29.625,1.25,8).union(key(28.525,1.15,1.2))
travel=cap.union(rod).union(pushed).convex_hull
cell=sh.box(80.5,79,110.5,121);lim=cell.buffer(.10,join_style='mitre')
j2=rect('J2',24.72,4.08)
step=P('结构/J2.step').read_text()
assert step.count('MANIFOLD_SOLID_BREP')==3 and '124.635706,-0.465' in step
rail=[]
for s in [-1,1]:rail.append(translate(rect('J2',13.8,.60),0,1.35*s))
rim=disc(origin,30.15).difference(disc(origin,29.05))
port=sh.box(88.7,122.1,114.4,133)
usb=sh.box(116,107.05,135,120.05)
window=disc(pos('ENC1'),6.30)
slot=key(30,5,8.8)
pocket=key(28.78,.54,10.64)
control=rim.difference(window.union(slot).union(pocket))
rear=rim.difference(port.union(usb))
front=disc(origin,32.35).difference(disc(origin,31.10))
# closed Z slices, separate parts, public coordinate convention X,-Y,Z above PCB plane
pieces=[];measure=[]
def check(tag,val):
 measure.append([tag,val]);print(tag,round(val,5))
 if val<=0:raise ValueError(tag)
def add(name,p,z,h):pieces.append((name,p,z,h))
add('J2',j2,-5.48,4.10)
for i,g in enumerate(rail):add('SPACER'+str(i),g,-1.38,.38)
add('SCREEN',disc((99.68,98.15),28.035),12.86,2.15)
add('BATT_MAX',cell,2.46,7.18)
# Removable insulated carrier rests on two side shelves. Install after testing & closing J5.
tabs=sh.union_all([sh.box(68,101.8,83,105.8),sh.box(109,109.1,131,112.6)])
tray=lim.union(tabs.intersection(disc(origin,28.82)))
add('TRAY',tray,2.16,.30)
shelf=tabs.intersection(disc(origin,29.05).difference(disc(origin,27.80)))
add('REST',shelf,1.88,.28)
# Seat is bonded to screen through a controlled 0.10–0.30 layer. Open the entire southern FPC sector.
seat=disc(origin,31.10).difference(disc((99.68,98.15),26.6)).difference(sh.box(86,109,110,134))
add('SEAT',seat,12.06,.60)
check('seat_outer_overlap',28.035-26.6-hypot(.375,.45))
check('seat_lower_FPC',12.06-(10.90+1.65-2*1.04-2*.75+2.06+.165))
check('tray_wall',tray.distance(rim))
check('shelf_width',28.82-27.80)
check('tray_h1',2.16-1.8-.1)
check('tray_h2',tray.distance(disc(pos('H2'),1.80)))
check('tray_cable',123.835706-max(y for x,y in tray.exterior.coords))
add('WHEEL',wheel,3.2,1.45)
add('DRIVE_HEX',shaft,.30,2.9)
# A section min 1.73 and B section min 1.70 across flats per drawing 3
check('hex_fit_AF',1.70-1.68)
check('shaft_floor',.30-.15)
check('shaft_engagement_min',2.7-.30-.35-.15)
check('encoder_to_wheel',3.20-2.80-.15)
# two integral stem retaining wings and a pair of hard stops
keybody=cap.union(rod)
for sign in (-1,1):
 wing=key(28.78,.46,4.7,sign*2.85)
 # cheek ends reach behind the rim, throat outside pusher
 stop=key(28.10,.30,2.2,sign*4.6)
 keybody=keybody.union(wing)

 add('GUIDE'+str(sign),stop.union(key(28.5,1.1,.6,sign*5.68)).difference(control),-.20,1.75)
 check('stop_x'+str(sign),wing.distance(stop))
 check('guide_y'+str(sign),wing.distance(key(28.5,1.1,.6,sign*5.68)))
add('KEY_ROOF',rim.intersection(slot.union(pocket)),1.55,3.45)
add('KEY_FLOOR',rim.intersection(slot.union(pocket)),-1,.80)
add('KEY',keybody,0,1.35)
add('RIM_REAR',rear,-7.45,6.45)
mic=(79.030842,90.535706)
rear_cover=disc(origin,30.15).difference(port).difference(disc(mic,.85))
for k,r in [('H1',1.50),('H2',1.25)]:
 rear_cover=rear_cover.difference(disc(pos(k),.9))
 add('BOSS_'+k,disc(pos(k),r).difference(disc(pos(k),.90)),-7.45,6.45)
add('MIC_SEAL',disc(mic,1.05).difference(disc(mic,.70)),-7.45,6.45)
add('REAR_COVER',rear_cover,-8.35,.90)
add('RIM_CTRL',control,-1,6)
add('RIM_FRONT',front,5,10.86)
# shoulder covers control ring, clears battery, descending cable and moving controls
add('STEP',disc(origin,31.10).difference(disc(origin,29.05)),5,.45)
for k,g in [('RF',ko),('H1_hole',disc(pos('H1'),.9)),('H2_head',disc(pos('H2'),1.8)),('J3',sh.union_all([geom(v[9])for v in d['pads']if v[0]=='J3'])),('J6',rect('J6',4.3,4.3)),('wall',rim),('J2',j2)]:
 check('cell_'+k,lim.distance(g))
check('H1_head_Z',2.46-1.8-.10)
check('antenna_wheel',sweep.distance(ko))
check('wheel_key',sweep.distance(travel))
check('wheel_open',sweep.distance(control));check('wheel_z',5-4.65-.15)
check('key_open',travel.distance(control));check('bridge',slot.distance(window))
check('dock_open',j2.distance(rear));check('J2_H2',j2.distance(disc(pos('H2'),1.35)))
for i,p in enumerate(rail):
 check('rail_pad_'+str(i),min(p.distance(geom(q[9]))for q in d['pads']if q[3]==3)-.10)
# Tolerance contracts, not measured values
ext=[]
for L,t,h in itertools.product([1.46,1.54],[.96,1.04],[.37,.39]):
 tip=L-t-h;assert .029999<tip<.210001
 ext.append([L,t,h,tip,.50-.165-.23-.05])
save('结构/尾脚.csv','脚长 板厚 垫厚 伸出 下垂后余隙',ext)
check('J2_worst',min(q[-1]for q in ext))
save('结构/间隙.csv','检查项 mm',measure)
save('结构/层表.csv','部件 底Z 厚度 X1 Y1 X2 Y2',[[k,z,h,*g.bounds]for k,g,z,h in pieces])
# geometric assembly, not a mould. shell shoulder terminates at same radius as front inner wall
def write(k,g,z,h):
 faces=[]
 def v(p,d):return (round(p[0],6),round(-p[1],6),round(d,6))
 for pg in sh.get_parts(sh.orient_polygons(g,exterior_cw=True)):
  for tr in sh.get_parts(sh.constrained_delaunay_triangles(pg)):
   q=list(sh.orient_polygons(tr,exterior_cw=True).exterior.coords)[:3]
   faces.extend([[v(p,z+h)for p in q],[v(p,z)for p in reversed(q)]])
  for r in [pg.exterior,*pg.interiors]:
   for p,q in zip(r.coords,list(r.coords)[1:]):
    faces.extend([[v(p,z),v(q,z),v(q,z+h)],[v(p,z),v(q,z+h),v(p,z+h)]])
 c=collections.Counter((f[i],f[(i+1)%3])for f in faces for i in range(3))
 assert all(i!=j and n==1 and c[j,i]==1 for (i,j),n in c.items()),k
 with open('结构/STL/'+k+'.stl','wb')as out:
  out.write(struct.pack('<80sI',b'R42C FIT ONLY - HOLD',len(faces)))
  for f in faces:
   n=np.cross(np.subtract(f[1],f[0]),np.subtract(f[2],f[0]));n=n/np.linalg.norm(n)
   out.write(struct.pack('<12fH',*n,*sum(f,()),0))
P('结构/STL').mkdir(exist_ok=True)
for p in pieces:write(*p)
# all co-existing solids & continuous key motion
moving={'KEY'}
coll=[]
for (n,g,z,h),(m,t,u,w)in itertools.combinations(pieces,2):
 dz=min(z+h,u+w)-max(z,u)
 if dz<1e-6:continue
 if (n in moving)!=(m in moving):
  if m in moving:g,t=t,g;n,m=m,n
  g=sh.union_all([g,translate(g,-.30*cos(math.radians(a)),-.30*sin(math.radians(a)))]+[key(28.63,.76,4.70,sign*2.85)for sign in (-1,1)])
 area=g.intersection(t).area
 if area>1e-7:coll.append((n,m,area,dz))
print('overlaps',coll)
assert not coll
