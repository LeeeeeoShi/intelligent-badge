import pcbnew as p,math,json,os
b=p.LoadBoard("Pro21_c16/Pro21_c16.kicad_pcb")
fs={f.GetReference():f for f in b.GetFootprints()}
bb=b.GetBoardEdgesBoundingBox();ox=bb.GetX();oy=bb.GetY()
def xy(v):return round((v.x-ox)/1e6,4),round((v.y-oy)/1e6,4)
def pos(x,y):return p.VECTOR2I(ox+round(x*1e6),oy+round(y*1e6))
def box(f):
 c=f.GetCourtyard(f.GetLayer());return c.BBox() if c.OutlineCount() else f.GetBoundingBox(False,False)
def rect(f):
 q=box(f);return (*xy(q.GetOrigin()),*xy(q.GetEnd()))

from pathlib import Path
import csv, heapq
dest=Path('Pro21_c16')
drc=json.load(open(dest/'drc.json'))
keep='PORT_DP PORT_DM SERVICE_DP SERVICE_DM'.split()
refs=next(z.GetFilledPolysList(p.In2_Cu)for z in b.Zones() if z.GetLayer()==p.In2_Cu and z.GetNetname()=='GND')
def get(r,i):return xy(next(t.GetPosition()for t in fs[r].Pads() if t.GetNumber()==str(i)))
def route(net,start,end):
 ed={};ds=[]
 for t in b.GetTracks():
  if t.GetNetname()!=net:continue
  assert t.Type()!=p.PCB_VIA_T and t.GetLayer()==p.B_Cu
  a=xy(t.GetStart());c=xy(t.GetEnd());ds.append((a,c))
  def add(a,c):
   ed.setdefault(a,{})[c]=math.dist(a,c)
  add(a,c);add(c,a)
  for i in range(1+math.ceil(math.dist(a,c)*50)):
   ang=math.atan2(c[1]-a[1],c[0]-a[0]);k=i/math.ceil(math.dist(a,c)*50)
   for q in [0,.105,-.105,.115,-.115,.20,-.20,.35,-.35]:
    x=a[0]+(c[0]-a[0])*k-q*math.sin(ang);y=a[1]+(c[1]-a[1])*k+q*math.cos(ang)
    if not refs.Contains(pos(x,y)):miss.add((net,abs(q),round(x,2),round(y,2)))
 heap=[(0,start)];seen=set()
 while heap:
  d,v=heapq.heappop(heap)
  if v in seen:continue
  if v==end:return d
  seen.add(v)
  for n,len1 in ed[v].items():
   if n not in seen:heapq.heappush(heap,(d+len1,n))
 raise RuntimeError((start,end,net))
miss=set()
rows=[]
for side in ['A','B']:
 ls=[]
 for pol,j,idx,n in [('DP','JP2',6,7),('DM','JP1',7,8)]:
  j1=get('J1',side+str(idx));jp=get(j,1);service=get(j,2)
  L=route('PORT_'+pol,j1,jp)
  K=route('SERVICE_'+pol,service,get('U21',n))
  extra=route('PORT_'+pol,jp,get('U2',1 if idx==6 else 3))
  ls.append(L+K)
  rows.append([side,pol,round(L,4),round(K,4),round(L+K,4),round(extra,4),0])
 print('A/B',side,'skew',round(ls[0]-ls[1],4))
with (dest/'usb_geometry.csv').open('w',encoding='utf-8-sig')as f:
 w=csv.writer(f);w.writerow(['接口方向','信号','J1到JP中心线mm','JP到U21中心线mm','合计不计0R本体mm','JP到ESD远端分支mm','换层孔']);w.writerows(rows)
print(rows);print('reference gaps',len(miss),sorted(miss)[:8])
for v in (0,.105,.115,.20,.35):print('offset',v,sum(i[1]==v for i in miss))
print('zones',[(z.GetLayer(),z.GetNetname(),round(z.GetFilledPolysList(z.GetLayer()).Area()/1e12,3))for z in b.Zones()])

print("GND / USB open items",len([v for v in drc['unconnected_items'] if any('['+k+']'in str(v) for k in keep+['GND','USB_RAW'])]))
assert not [v for v in drc['unconnected_items'] if any('['+k+']'in str(v) for k in keep+['GND','USB_RAW'])]
