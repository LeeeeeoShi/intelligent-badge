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
wheel=disc(pos('ENC1'),5.6);sweep=disc(pos('ENC1'),5.85)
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
slot=key(30,5,9.2)
control=rim.difference(window.union(slot))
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
add('WHEEL',wheel,3.2,1.45)
add('CAP',cap,0,1.35);add('PUSH',rod,0,1.35)
add('RIM_REAR',rear,-6.05,5.05)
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
A=P('结构/STEP实读.csv')
for v in rows(A):
 k=v['Ref'];g=sh.box(*map(float,list(v.values())[2:6]))
 if v['面']=='F':
  if g.intersects(lim):check('cell_z_'+k,2.46-float(v['高'])-.1)
  if k not in ['SW1','ENC1']:assert travel.disjoint(g)and sweep.disjoint(g),k
  assert g.disjoint(control),k
 else:assert g.disjoint(rear),k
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
  out.write(struct.pack('<80sI',b'R42B FIT ONLY - HOLD',len(faces)))
  for f in faces:
   n=np.cross(np.subtract(f[1],f[0]),np.subtract(f[2],f[0]));n=n/np.linalg.norm(n)
   out.write(struct.pack('<12fH',*n,*sum(f,()),0))
P('结构/STL').mkdir(exist_ok=True)
for p in pieces:write(*p)
