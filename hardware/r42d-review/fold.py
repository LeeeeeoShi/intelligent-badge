from production import *
import numpy as np
from math import pi,hypot,sin,cos,tan,atan2,degrees
d=get('Pro21_c50')
def pos(k):return d['fp'][k][1:3]
results=[];summary=[];points=[]
for case,root_shift,zmax,cover,rstep,rup,bounds in [
 ('D',1.85,13.5,.4,31.10,31.10,[[1.45,1.65],[10.40,10.60],[1.04,1.08],[.75,.80]])]:
 local=[]
 for L,i,W,dx,dy,exitY,h,q,B,R,r in itertools.product([49.7,50.3],[1.1,1.5],[9.3,9.7],[-.375,.375],[-.45,.45],[120.200706,120.655706],[.50,.70],*bounds):
  x0=99.68+dx; y0=129.62-root_shift+dy+.15; u=5.80; xf=pos('J5')[0]
  z=B+q; a=z-2*R; b=a-2*r; c=b-2*r; V=c+2.06-h-2*r
  yt=exitY+5.30-i+2*r;available=L-.15-pi*(R+r)-V-5.30-y0+yt
  angle=atan2(x0-xf,available);cs=cos(angle);sn=sin(angle)
  straight=available/(2*cs*cs)-pi*r/cs
  end=.15+u*tan(angle); y2=yt+end
  north=L-(.15+pi*(R+r)+straight+2*pi*r/cs+end+V+5.3)
  residual=hypot(x0-straight*sin(2*angle)-2*pi*r*sn-xf,y0-north+straight*cos(2*angle)-2*pi*r*sn*sn/cs-y2)
  assert residual<1e-8
  root=hypot(abs(dx)+u,y0+R+.165-100)
  corner=hypot(28.035,0)+hypot(dx,root_shift-dy)
  t=(xf-99.68)*cs+(y2-100)*sn;v=(99.68-xf)*sn+(y2-100)*cs
  upper=hypot(max(abs(t-u/cs),abs(t+u/cs+pi*r*tan(angle))),abs(v)+r+.165)
  base=hypot(99.68-xf+W/2,yt-r+.165-100)
  tail=h-.165
  item=[case,L,i,W,dx,dy,exitY,h,q,B,R,r,degrees(angle),north,straight,end,V,root,corner,upper,base,rstep-max(root,corner),rup-upper,29.05-base,zmax-cover-B-2.15,B-a-.165,b-.165-7.58,tail-.23-.05,yt-2*r-.165-121.1]
  local.append(item);results.append(item)
  if len(local)==1:
   points.extend([[case,'根',x0,y0,z],[case,'回折',x0,y0,a],[case,'斜入',x0,y0-north,a],[case,'斜出',xf,y2,c],[case,'垂降入口',xf,yt,c],[case,'屏座',xf,exitY,-2.06+h]])
 vals=np.asarray([v[1:] for v in local]);print(case,len(local),'extrema',np.round(vals[:,16:20].max(0),5),'clear',np.round(vals[:,20:].min(0),5))
 summary.append([case,len(local),*vals[:,16:20].max(0),*vals[:,20:].min(0)])
save('结构/折返组合.csv','案 L i W dx dy 出口Y 触点高 根偏高 屏底Z R r 角 北直 斜直 尾直 降直 根半径 屏半径 上折 下折 屏阶余 上层余 下层余 前盖余 屏背余 电池余 焊后下垂余 下降避电池',results)
save('结构/折返汇总.csv','案 组合 根半径 屏半径 上折 下折 屏阶余 上层余 下层余 前盖余 屏背余 电池余 焊后下垂余 下降避电池',summary)
save('结构/折返首组合截面.csv','案 位置 X Y Z',points)
assert len(results)==2048
assert min(min(q[-8:]) for q in results)>0
print('shortest',np.min(np.array([q[14:18]for q in results]),axis=0))
