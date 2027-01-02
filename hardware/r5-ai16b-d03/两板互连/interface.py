"""Read two tables produced by audit.py and the D01 tables. Write only to a new directory."""
import csv,sys,itertools,math
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
A,D,O=map(Path,sys.argv[1:]);O.mkdir(exist_ok=True,parents=True)
def rows(f):
 with f.open(encoding='utf-8-sig',newline='')as t:return list(csv.reader(t))[1:]
def save(name,arr):
 with (O/(name+'.csv')).open('x',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(arr)
def f(v):return round(v,6)
src=rows(next(A.glob('02*csv')))
M,L='主板','Link51'
def pads(b,k):
 v=[r for r in src if r[:2]==[b,k]]
 assert len(v)==len(set(r[2]for r in v)) and v,k
 return {int(r[2]):r for r in v}
def net(b,k,s):
 z=pads(b,k)
 assert [z[i][3]or'-' for i in range(1,len(z)+1)]==s.split(),k
for k,s in {'J2':'DOCK_RETURN_RAW ACC_WAKE_LED ACC_TX ACC_RX_LED ACC_KEY DOCK_RAW','Q7':'RETURN_GATE GND DOCK_RETURN_RAW','R25':'VDD_3V17 SDA','R26':'VDD_3V17 SCL','J8':'BAT GND NTC_SENS','J6':'SPK_P SPK_N - -','J7':'VDD_3V17 MOTOR_N - -','U2':'PORT_DP GND PORT_DM PORT_DM BRIDGE_3V3 PORT_DP'}.items():net(M,k,s)
for k,s in {'U1':'SDA SCL WK_N - - - SWIO - TXD RXD NRST - - GND VDD_3V17 -','U2':'A_WK DOCK_RETURN_RAW GND WK_N','U3':'A_RX DOCK_RETURN_RAW GND RXD','U4':'A_TX TXD DOCK_RETURN_RAW ACC_TX','R1':'VDD_3V17 WK_N','R2':'VDD_3V17 RXD','R3':'VDD_3V17 A_TX','R4':'ACC_WAKE_LED A_WK','R5':'ACC_RX_LED A_RX','R6':'VDD_3V17 NRST','R7':'VDD_3V17 TXD','TP1':'SWIO','TP2':'GND','TP3':'VDD_3V17'}.items():net(L,k,s)
parts={(r[0],r[1]):r[10]for r in rows(next(A.glob('01*csv')))}
for i in range(1,8):assert parts[L,'R'+str(i)]==('0603WAF3300T5E' if i in (3,4,5)else '0603WAF1002T5E')
assert parts[M,'R25']==parts[M,'R26']=='0603WAF4701T5E'
assert parts[L,'U2']==parts[L,'U3']==parts[L,'U4']=='LTV-217-B-G'
out=[['两端同号','网名','主板底X','主板底Y','Link51顶X','Link51顶Y','图面核对','说明']]
xy={}
desc=iter(['供电，TP3','逻辑地，TP2','Q7.3 回路，禁接逻辑地','U4.4 外发，需对端上拉','经R5至U3，点亮后RXD低','经R4至U2，点亮后WK_N低','R25至主轨，U1.1','R26至主轨，U1.2'])
for k,s in [('J9','VDD_3V17 GND DOCK_RETURN_RAW ACC_TX ACC_RX_LED ACC_WAKE_LED'),('J10','SDA SCL')]:
 for b in (M,L):net(b,k,s)
 for i,n in enumerate(s.split(),1):
  a,b=pads(M,k)[i],pads(L,k)[i]
  assert a[4]=='2' and b[4]=='1'
  p=k+'.'+str(i)
  xy[p]=[tuple(map(float,z[5:7]))for z in(a,b)]
  out.append([p,n,*a[5:7],*b[5:7],'同网',next(desc)])
save('01_八线逐针对照',out)
out=[['端点甲','端点乙','主板间距mm','配套间距mm','差绝对值mm','刚性同号对接必要条件']]
for a,b in itertools.combinations(xy,2):
 m,l=[math.dist(xy[a][i],xy[b][i])for i in(0,1)]
 ok=abs(m-l)<1e-5
 assert ok==(a.split('.')[0]==b.split('.')[0])
 out.append([a,b,f(m),f(l),f(abs(m-l)),'等距' if ok else '不等距'])
save('02_同号盘距',out)
print('J9.6–J10.1',next(r for r in out if r[:2]==['J9.6','J10.1']))
out=[['场景','驱动V','假设VF','低端及线损V','串阻Ω','正向mA','假设10k上拉电压V','目标0.4V灌流mA','所需电流比%','发送端含R7下拉需求mA']]
for side in ('发','收'):
 for v,vf,drop,r in itertools.product((3,3.17,3.366)if side=='发'else(3.3,5),(1,1.2,1.4),(0,0.2,0.4),(323.4,330,336.6)):
  led=1000*(v-vf-drop)/r
  for pull in ((3.3,5)if side=='发'else(3,3.17,3.366)):
   io=(pull-.4)/10
   out.append([side,v,vf,drop,r,f(led),pull,f(io),f(100*io/led),f(led+(v-drop)/10)if side=='发'else''])
save('03_光耦假设负载',out)
out=[['位号','相邻件','面','静态净距mm','每件内移mm','剩余mm','判读']]
box=rows(next(D.glob('15*/*全件XYZ.csv')))
assert len(box)==230
def space(a,b):
 return math.hypot(*[max(0,float(a[i])-float(b[i+2]),float(b[i])-float(a[i+2]))for i in (7,8)])
for a in box:
 if a[5]!='True' and a[0]not in('J3','J8'):continue
 dist,near=min((space(a,b),b[0])for b in box if b[1]==a[1] and b[0]!=a[0] and b[5]=='True')
 assert abs(dist-float(a[15]))<.00011,(a[0],near,dist,a[15])
 for t in (0,.05,.1,.15,.2,.25):
  gap=round(dist-2*t,6)
  out.append([a[0],near,a[1],f(dist),t,gap,'可能相交'if gap<0 else '相切'if gap==0 else '仍有余量'])
for a,b,l,x,z,y,*_ in rows(next(D.glob('08*/*48*csv'))):
 r,=[r for r in out if r[0]==a and r[4]==float(x)]
 assert abs(r[5]-float(y))<.00011 and abs(r[3]-float(z))<.00011,(r,a,b)
print('assembly',len(out)-1,min(r[5]for r in out[1:]if r[4]==.1))
save('04_装配包络独立核算',out)
