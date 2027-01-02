"""Read only AI16B public D01 review evidence. Python 3.9+, standard library. Run with public D01 folder as argument."""
from pathlib import Path
from itertools import product
import sys,json,hashlib,math,csv
root=Path(sys.argv[1])
d=Path(__file__).resolve().parent
src=root/'checks/schExt16B.json'
tab=root/'06_供电与功耗/AI16B_双脚逆向漏电联合回灌.csv'
def csvout(name,rows):
 with (d/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
parts={c['props']['Designator']:c for c in json.loads(src.read_bytes())['net']['components'].values()}
def net(k):return {str(a):v['net']for a,v in parts[k]['pinInfoMap'].items()}
def pins(n):return sorted(k+'.'+p for k in parts for p,t in net(k).items() if t==n)
assert pins('USB_PROOF')==['R123.2','R124.1','U24.9']
assert pins('DOCK_SENSE')==['R115.2','R116.1','U24.8']
assert pins('BRIDGE_DETECT')==['D10.1','Q6.1','R87.2','R88.1']
assert net('D10')['2']=='GND' and net('U24')['14']=='DOCK_OK_N' and parts['U24']['props']['Manufacturer Part']=='LM339LVDYYR'
assert net('Q11')=={'1':'DOCK_REV','2':'GND','3':'USB_BLEED'} and net('R125')=={'1':'USB_FUSED','2':'USB_BLEED'}
def R(ref,s):
 b=parts['R'+str(ref)]['props']
 assert b['Tolerance']=='±0.1%' and b['Temperature Coefficient'].startswith('±25ppm')
 return float(b['Value'].replace('kΩ',''))*1000*(1+s*.001)*(1+s*25e-6*100)
assert parts['C5']['props']['Value']=='1uF' and parts['C206']['props']['Value']=='100nF'
with tab.open(encoding='utf-8-sig')as f:old={float(t[3]):t for t in list(csv.reader(f))[1:] if t[:3]==['4','100','250']}
# uA denotes extra current into USB_PROOF and out of DOCK_SENSE in equal magnitude.
def calc(dock=4.,ron=100.,ifb=250.,extra=2.,short=False,ofs=6.007):
 out=[]
 for signs in product((-1,1),repeat=4):
  a,b,c,e=(R(ref,s)for ref,s in zip([123,124,115,116],signs))
  ku=b/(a+b);kd=e/(c+e);ru=a*ku;rd=c*kd
  branch=R(87,1)+(0 if short else R(88,1))
  r=1/(1/(R(125,1)+ron)+1/branch+1/(a+b))
  # Nodal solution at USB_FUSED. At steady state Vtp9 = (Iback+ku*Iextra)*r
  vi=(ifb+ku*extra)*r*1e-6
  v8=kd*dock-rd*extra*1e-6
  v9=ku*vi+ru*extra*1e-6
  margin=v8-v9-ofs/1000
  vt=(v8-ofs/1000-ru*extra*1e-6)/ku
  critical=(kd*dock-ofs/1000-ku*ifb*1e-6*r)*1e6/(rd+ru+ku*ku*r)
  backmax=(vt/r)*1e6-extra*ku
  assert abs(margin-ku*(vt-vi))<1e-10
  for u0,scale in product((4.5,5.,5.5),(.9,1,1.1)):
   tm=r*1.1*scale*.001*math.log((u0-vi)/(vt-vi)) if margin>0 else None
   out.append([*signs,u0,scale,r,v8,v9,ku*u0+ru*extra*1e-6,vt,vi,margin*1e3,critical,backmax,tm])
 return out
hdr=['R123方向','R124方向','R115方向','R116方向','USB初值V','电容倍数','总等效Ω','U24.8 V','U24.9稳态V','U24.9初值V','TP9交越阈值V','TP9稳态V','稳态释放余量mV','每脚额外漏电临界µA','USB回灌临界µA','到阈时间ms（空为不越阈）']
detail=[['底座V','D10路径','额外每脚µA']+hdr]
summary=[['底座V','D10路径','额外每脚µA','组合数','不越阈','最小释放余量mV','每脚额外临界最小µA','最小回灌临界µA','最慢可达ms','最小8脚V','最大9脚初值V','与D01回归']]
for dock,short,k in product([4.,4.5,5.5],[False,True],[0,0.000005,.005,.1,1,1.5,2.,5.]):
 rows=calc(dock=dock,short=short,extra=k)
 mode='D10硬短，R87' if short else 'D10不导通，R87+R88'
 n=sum(t[-1]is None for t in rows)
 ms=max((t[-1]for t in rows if t[-1]is not None),default=None)
 limited=min(t[-2]for t in rows)
 flag='补算'
 if dock==4 and not short and k in old:
  y=old[k];assert int(y[4])==len(rows) and int(y[5])==n
  assert math.isclose(limited,float(y[7]),abs_tol=1e-9)
  assert (ms is None and y[6]=='') or math.isclose(ms,float(y[6]),abs_tol=1e-9)
  flag='D01行回归一致'
 summary.append([dock,mode,k,len(rows),n,min(t[-4]for t in rows),min(t[-3]for t in rows),limited,ms,min(t[7]for t in rows),max(t[9]for t in rows),flag])
 if dock==4 and k in (1.,2.):detail.extend([[dock,mode,k]+t for t in rows])
assert sum(t[-1]=='D01行回归一致'for t in summary)==6
csvout('U24_释放回灌复算.csv',summary)
csvout('U24_四伏底座576组.csv',detail)
for p in (src,tab):print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name)
for r in summary[1:]:
 if r[0]==4 and r[2]in (0.000005,1,1.5,2):print(r)
# Hypothetical DOCK_REV divider changes only. No order code, sourcing, assembly or production approval implied.
base_R=R
def R(ref,s):
 return base_R(ref,s)*({115:hi/100,116:lo/23.7}.get(ref,1))
def blocking(extra,usb=3.6,dock=5.5):
 vals=[]
 for signs in product((-1,1),repeat=4):
  a,b,c,e=(R(ref,s)for ref,s in zip([123,124,115,116],signs))
  ku=b/(a+b);kd=e/(c+e);ru=a*ku;rd=c*kd
  source=.6
  assert parts['R121']['props']['Value']=='887kΩ' and parts['R121']['props']['Tolerance']=='±1%' and parts['R121']['props']['Temperature Coefficient'].startswith('±100ppm')
  r121=887000*.99*.99
  # D10 hard short, arm Q11 loss upper model, use no internal pulldown impedance in series with R121.
  v=(usb-source*(.1+extra*1e-6*ku))/(1+source*(1/(a+b)+1/R(87,-1)+1/R(125,-1)+1/r121))
  vals.append((v*ku-dock*kd-.006007-extra*(ru+rd)*1e-6)*1e3)
 return min(vals)
hyp=[['R115 kΩ','R116 kΩ','DOCK_SENSE标称分压比','5.5V底座分压标称µA','比D01多取底座µA','每脚额外µA','4V释放不越阈数','释放最小余量mV','最慢可交越ms','每脚额外临界最小µA','3.6V开路USB与5.5V底座闭锁最小mV','两情景均有正余量','备注']]
for hi,lo in [(100,23.7),(56.2,13.3),(42.2,10),(37.4,8.87),(31.6,7.5),(23.7,5.62),(10,2.37)]:
 for extra in (1,2,2.5):
  rows=calc(extra=extra);min_m=min(t[-4]for t in rows);min_b=blocking(extra)
  hyp.append([hi,lo,lo/(hi+lo),5500/(hi+lo),5500/(hi+lo)-5500/123.7,extra,sum(t[-1]is None for t in rows),min_m,max((t[-1]for t in rows if t[-1]is not None),default=''),min(t[-3]for t in rows),min_b,min_m>0 and min_b>0,'现版基线' if hi==100 else '分压假设，未改板。阻差及温漂沿用原分压模型，需复核功耗、瞬态及新物料'])
csvout('U24_底座分压选值筛查.csv',hyp)
for r in hyp[1:]:
 if r[5]==2:print(r)
bounds=[['R115 kΩ','R116 kΩ','原值分压比差异%','要求实际分压比严格下界','实际分压比最小值','实际分压比最大值','要求实际分压比严格上界','覆盖保守窗口','判据']]
for hi,lo,*rest in hyp[1:]:
 if rest[3]!=2:continue
 # conservative: allow max R115 for denominator regardless of actual divider ratio.
 v9r=max(t[8] for t in calc(extra=2))
 v9b=float('inf')
 for s1,s2 in product((-1,1),repeat=2):
  a,b=R(123,s1),R(124,s2);k=b/(a+b)
  v=(3.6-.6*(.1+2e-6*k))/(1+.6*(1/(a+b)+1/R(87,-1)+1/R(125,-1)+1/(887000*.99*.99)))
  v9b=min(v9b,k*v-2e-6*k*a)
 low=(v9r+.006007)/(4-2e-6*R(115,1))
 high=(v9b-.006007)/(5.5+2e-6*R(115,1))
 rmin=R(116,-1)/(R(115,1)+R(116,-1))
 rmax=R(116,1)/(R(115,-1)+R(116,1))
 bounds.append([hi,lo,(lo/(hi+lo)/(23.7/123.7)-1)*100,low,rmin,rmax,high,low<rmin<=rmax<high,'双脚各2µA，100℃温差、0.1%与25ppm方向不利，底座4V释放与5.5V闭锁，要求稳态正余量，不含其他噪声'])
 assert math.isclose((rmin-low)*(4-2e-6*R(115,1))*1000,rest[5],abs_tol=1e-8)
 if low<rmin<=rmax<high:assert rest[9]
csvout('U24_底座分压容差窗.csv',bounds)
