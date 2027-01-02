"""Offline stress tests. Read D01 directory. Run on a copy with Python 3.10+ and numpy."""
import csv,json,math,sys
from pathlib import Path
from itertools import product
import numpy as np
if not __debug__:raise RuntimeError('assertions required')
d=Path(__file__).resolve().parent
root=Path(sys.argv[1])
def read(k):
 with (root/'06_供电与功耗'/('AI16B_'+k+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))[1:]
def write(k,rows):
 with (d/(k+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
print('numpy',np.__version__)
for suffix in ['S2','Ext16B']:
 sch=json.loads((root/f'checks/sch{suffix}.json').read_bytes())
 assert sch['pass'] and not sch['drc']
 cm={c['props']['Designator']:c for c in sch['net']['components'].values()}
 def nets(r):return {k:v['net']for k,v in cm[r]['pinInfoMap'].items()}
 def value(r):return cm[r]['props']['Value']
 for r,spec in {'U12':'SGM2521AYS8G/TR','U23':'TPS7A2433DBVR','U32':'TLV809EA29DBZR','U4':'BQ24073RGTR','U3':'MX5050S3028A2'}.items():assert cm[r]['props']['Manufacturer Part']==spec
 for r,pin,net in [('U12',2,'INPUT_SS'),('U12',4,'INPUT_OR_RAW'),('U12',5,'CHG_IN'),('U23',1,'CHG_IN'),('U23',3,'CHG_IN'),('U23',5,'BRIDGE_3V3'),('U32',2,'BRIDGE_OK'),('U32',3,'BRIDGE_3V3'),('Q9',1,'BRIDGE_OK'),('Q9',3,'EN1'),('U4',6,'EN1'),('R207',1,'EN1'),('R207',2,'CHG_IN'),('R208',1,'EN2'),('R208',2,'CHG_IN')]:
  assert nets(r)[str(pin)]==net
 assert value('C56')=='9.1nF' and set(nets('C56').values())=={'INPUT_SS','GND'}
 p=[['网络','并联电容和标称值','合计µF','备注']];caps=[]
 for name in ['USB_FUSED','INPUT_OR_RAW','CHG_IN','BRIDGE_3V3']:
  names=sorted(k for k in cm if k.startswith('C')and set(nets(k).values())=={name,'GND'})
  caps.append(math.fsum(float(value(k)[:-2])*{'uF':1,'nF':.001}[value(k)[-2:]] for k in names))
  p.append([name,' '.join(k+'='+value(k)for k in names),caps[-1],'仅并联对地的标称值，未含结电容或寄生'])
 assert np.allclose(caps,[1.1,.2,6,1.82],atol=1e-9)
write('01_输入与桥电容',p)
# Ramp response for a series RLC, in us, A, uF and uH. Count positive lobes separately.
def contact(V,R,L,C,t,step):
 z=R/(2*L);sq=z*z-1/(L*C);x=np.arange(0,t+max(30,32*L/R),step)
 def kernel(y):
  if sq<0:
   b=math.sqrt(-sq)
   return 1-np.exp(-z*y)*(np.cos(b*y)+z/b*np.sin(b*y))
  if sq==0:return 1-(1+z*y)*np.exp(-z*y)
  b=math.sqrt(sq)
  return 1-((z+b)*np.exp((b-z)*y)-(z-b)*np.exp((-z-b)*y))/(2*b)
 i=C*(V/t)*(kernel(x)-kernel(np.maximum(0,x-t)))
 def area(y):return float((.5*step)*(y[1:]+y[:-1]).sum())
 return [float(i.max()),area(i),area(np.maximum(i,0)),area(np.maximum(i-.1,0)),area(np.where(i>.1,i,0)),float(i.min())]
front=[['USB终压V','串阻Ω','串联µH','前容µF','爬升µs','峰A','净电荷µC','正向电荷µC','超过100mA部分积分µC','超过100mA时全电流积分µC','最小A','前容末V','4ns与2ns超额差µC','D01峰值误差A']]
known={(float(a),float(b),float(c),round(float(e),8),float(t)):float(peak)for k,a,b,c,e,t,_,peak,*_ in read('接触前段RLC')if k=='USB'}
for v,r,l,b,t in product((4.5,5.,5.5),(.15,.35,.8),(.1,.5,1.5),(.8,1.,1.1,1.265),(1,5,10,50,100)):
 c=math.fsum(caps[:2])*b;old=known.get((v,r,l,round(c,8),t))
 a=contact(v,r,l,c,t,.004);q=contact(v,r,l,c,t,.002)
 assert abs(q[1]-v*c)<.001 and abs(q[3]-a[3])<.001
 if old is not None:assert abs(old-a[0])<1e-8
 front.append([v,r,l,c,t,*q,q[1]/c,abs(a[3]-q[3]),''if old is None else abs(old-a[0])])
assert len(known)==sum(r[-1]!=''for r in front[1:])==405
write('02_前段电荷与峰值',front)
dv=1.33*5.10/(9.1*.95*.997)
rear=[['桥上升ms','容值倍数','桥工作mA','其他mA','直接容充mA','桥充电µC','分段均流mA','矩形超额µC','矩形过线时全部µC','桥爬升满足100mA筛查最短ms','工作加直充mA','距100mA持续余量mA']]
for row in read('启动外推与并发界限'):
 t,b,i,j=map(float,row[:4]);q=caps[3]*b*3.366;direct=dv*caps[2]*b;total=direct+i+j+q/t
 assert abs(total-float(row[7]))<1e-8 and direct+i+j<100
 rear.append([t,b,i,j,direct,q,total,max(0,(total-100)*t),total*t if total>100 else 0,q/(100-direct-i-j),direct+i+j,100-direct-i-j])
assert len(rear)==1201
write('03_后段矩形等效积分',rear)
bmax=max(r[5]for r in rear[1:])
print('front worst',max(front[1:],key=lambda r:r[8]))
print('rear worst',max(rear[1:],key=lambda r:r[7]))
print('rear ref',[q for q in rear[1:] if q[:4]==[.1,1.265,25.,0.]])
print('conditional upper',max(r[7]for r in front[1:])+bmax,'base',max(r[10]for r in rear[1:]))
# Dock sources a constant load before USB ramps. Apply the one-way path equation independently.
def current(vu,vd,ru,rd,i):
 return min(i,max(0.,(vu-vd+i*rd)/(ru+rd)))
for t in read('双源分流KCL'):
 u,v,r,s,i=map(float,t[:5]);assert abs(current(u,v,r,s,i/1000)*1000-float(t[6]))<1e-6
assert len(read('双源分流KCL'))==2970
def resistance(k,s):
 return float(value('R'+str(k)).replace('kΩ',''))*(1+s*.001)*(1+s*.0025)
from functools import lru_cache
@lru_cache(None)
def threshold(v):
 return max(((v*b/(a+b)+.006007)*(x+y)/y)for a,b,x,y in ([resistance(k,u)for k,u in zip((115,116,123,124),sg)] for sg in product((-1,1),repeat=4)))
def window(u,v,r,s,i,tr,de):
 zero=v-i*s;full=v+i*r;crit=threshold(zero)
 assert crit<zero and crit<u
 end=tr*crit/u+de
 def share(t):return current(min(u,u*t/tr),v,r,s,i)
 knots=sorted({0.,end}|{t for t in (tr*zero/u,tr*full/u,tr*(zero+.1*(r+s))/u,tr)if 0<t<end})
 q=over=whole=0.
 for a,b in zip(knots,knots[1:]):
  avg=(share(a)+share(b))*.5
  q+=avg*(b-a)
  if avg>.1+1e-12:
   over+=(avg-.1)*(b-a);whole+=avg*(b-a)
 return [crit,end,share(end)*1000,q,over,whole]
warm=[['USB终值V','底座开路V','USB串Ω','底座串Ω','负载mA','USB上升µs','从检出到撤流总延迟µs','检出上界V','撤流时刻µs','USB末端分流mA','仅分流电荷µC','仅分流超额µC','超线段分流全电荷µC','分流超额越50µC参照']]
for u,v,r,s,ma,t,latency in product([4.,4.5,5.,5.5],[4.,4.5,5.,5.5],[.08,.25,.6],[.08,.25,.6],[100.,295.,397.,500.],[1,10,50,100,500,1000,5000],[.5,2,5,10,50,100,200,500]):
 a=window(u,v,r,s,ma/1000,t,latency)
 assert 0<=a[4]<=a[5]+1e-10 and a[5]<=a[3]+1e-10
 warm.append([u,v,r,s,ma,t,latency,*a,int(a[4]>50)])
# Midpoint quadrature check on a deterministic subset
for row in warm[1::187]:
 u,v,r,s,ma,t,latency,crit,end,*_=row
 time=(np.arange(40000)+.5)*end/40000
 i=np.clip((np.minimum(u,u*time/t)-v+ma*.001*s)/(r+s),0.,ma*.001)
 assert abs(np.maximum(i-.1,0).mean()*end-row[11])<.002
summary=[['负载mA','总延迟µs','工况','分流超额越50µC数','最大超额µC','最大分流电荷µC','风险最大示例USB_V','底座V','USB串Ω','底座串Ω','上升µs']]
for ma,dt in sorted(set((a[4],a[6]) for a in warm[1:])):
 line=[r for r in warm[1:] if r[4]==ma and r[6]==dt];z=max(line,key=lambda a:a[11])
 summary.append([ma,dt,len(line),sum(r[13]for r in line),z[11],max(r[10]for r in line),*z[:4],z[5]])
print('warm',len(warm)-1,'over',sum(r[13]for r in warm[1:]))
print('397',[q[:6]for q in summary[1:]if q[0]==397])
print('example',[a for a in warm if a[:6]==[5.5,5.,.25,.25,397,10] and a[6] in (100,200,500)])
write('04_热插分流汇总',summary)
write('05_热插分流明细',[warm[0]]+[[round(x,9) for x in r] for r in warm[1:]])

# U4 programmed current. Includes input to the system and battery. The bridge bypasses U4.
limits=[['用途','电阻','名义Ω','最小系数AΩ','典型系数AΩ','最大系数AΩ','模型最小mA','模型典型mA','模型最大mA','条件']]
for label,ref,net,ko in [('输入限流','R17','ILIM',(1330,1525,1720)),('电池快充','R16','ISET',(797,890,975))]:
 assert set(nets(ref).values())=={net,'GND'} and cm[ref]['props']['Tolerance']=='±1%' and cm[ref]['props']['Temperature Coefficient'].startswith('±100ppm')
 r=1000*float(value(ref).replace('kΩ',''))
 limits.append([label,ref,r,*ko,ko[0]*1000/(r*1.01**2),ko[1]*1000/r,ko[2]*1000/(r*.99**2),'EN2=1 EN1=0，温差100℃压力假设。输入和电池电流不能相加，桥侧另算'])
write('06_U4电流边界',limits)
print('bounds',limits[1][6:9],limits[2][6:9])
filtered=[a for a in warm[1:] if a[0]>=4.5 and a[1]-a[3]*a[4]/1000>=4.5]
assert len(filtered)==12096 and sum(a[13]for a in filtered)==325
print('input sweep',len(filtered),sum(a[13]for a in filtered))
# 8 sink conditions, preserved as a plan, never filled in with model values.
v=[['编号','接入前板侧','测试端条件','USB电流轨迹','底座电流轨迹','最坏区段电荷','示波器和夹具','U24与U4换态延迟','试验状态','附加条件']]
for power,state in product(['未供电','预供电'],['Rp默认','Rp 1.5 A','Rp 3 A','未连接状态']):
 v.append([len(v),power,state,'','','','','','未执行，仅计划','须以获准工装、实际源与已签条件复核，保留原始波形和USBET报告。预供电区分电池和底座'])
write('07_USB接入待验工况',v)
