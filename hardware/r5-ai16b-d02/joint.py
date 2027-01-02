"""Offline joint stress screen only. No source changes or purchasing data."""
from pathlib import Path
from itertools import product
import csv,math
D=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError("assertions required")
def rows(f):
 with f.open(encoding='utf-8-sig')as b:return list(csv.reader(b))[1:]
def out(n,data):
 with (D/n).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(data)
budget={r[0]:float(r[1])for r in rows(next((D/'挂起').glob('01_*.csv')))}
base=sum(budget.values())-budget['Q11关断']-budget['R87+88']-budget['R123+124']-budget['R117']
assert abs(sum(budget.values())-1910.9658)<.001
low=.999*.9975;high=1.001*1.0025
def analyze(c,e,a,b,w,p,extra=2,back=250,ron=.1):
 # All values in kOhm. Allow ±0.1% plus 25 ppm/K ×100K except R118 with ±1% plus 100ppm/K ×100K.
 # Factorize the four independent divider corners to avoid discarding extreme cases.
 rel=lock=99;max12=0;time=0
 for kc,ke in product((low,high),repeat=2):
  C=c*kc;E=e*ke;kd=E/(C+E)
  rel=min(rel,kd*(4-C*extra*.001))
  lock=min(lock,-kd*(5.5+C*extra*.001))
 rel-=.006007;lock-=.006007
 mr=mb=99
 for ka,kb in product((low,high),repeat=2):
  A=a*ka;B=b*kb;ku=B/(A+B)
  r=1/(1/(A+B)+1/((56.2+45.3)*high)+1/(w*high+ron))
  end=(back+extra*ku)*r*.001;comp=ku*(end+A*extra*.001)
  mr=min(mr,rel-comp)
  if rel>comp:time=max(time,1.21*r*math.log((5.5-end)*ku/(rel-comp)))
  g=1/(A+B)+1/(56.2*low)+1/(w*low)+1/(887*.99*.99)
  v=(3.6-.6*(.1+ku*extra*1e-6))/(1+.0006*g)
  mb=min(mb,lock+ku*(v-A*extra*.001))
  max12=max(max12,ku*(12+A*extra*.001))
 br=5500/low*(1/56.2+1/(a+b)+1/w)
 normal=base+br+budget['R117']+20
 both=base+br+3366/(p*.99*.99)
 return [mr*1e3,mb*1e3,time if mr>0 else '',2500-normal,2500-both,3-p*1.01*1.01*.020,max12,5500/(c+e),5500/(a+b)]
def good(v):
 return min(v[0],v[1])>0 and min(v[3:5])>=50 and v[5]>1.87 and v[6]<5.5
ref=(100,23.7,47,22,11,10)
v=analyze(*ref)
assert abs(v[0]+15.895967)<.0001 and abs(v[1]+10.839290)<.0001 and abs(v[4]+238.67)<.1,v
print('ref',v)
local=[10,10.5,11,11.3,11.5,11.8,12,22,23.2,23.7,24,24.3,24.9,25.5,47,56,60.4,62,68,100,115]
# Local values are drawn from prior design data, not a stock check.
pull=[10,27,33,39,47,56]
samples=[ref,ref[:-1]+(39,),(42.2,10.,47,22,11,39),(31.6,7.5,47,22,11,39),(23.7,5.62,22,10,14.7,39),(47,11,22,10,14.7,39)]
summary=[['范围','五只精密电阻组合数','仅静态及12V筛后','再遍历6个R118值后符合组合数','加高态2.4V观察值后数量','加270µA回灌压力后数量']]
def screen(label,dock,usb,bleed):
 best=[];cnt=ns=nt=0
 for a,b,w in product(*usb,bleed):
  ku=b/(a+b)
  if ku*12>=5.5:continue
  for c,e in product(*dock):
   kd=e/(c+e)
   if 5.5*kd>=3.54*ku:continue
   # Discard a nominal release failure before adding adverse mismatch and leakage.
   if 4*kd<=ku*.25/(1/(a+b)+1/101.5+1/(w+.1)):continue
   x=analyze(c,e,a,b,w,39)
   if min(x[:2])<=0 or x[6]>=5.5:continue
   cnt+=1
   for p in pull:
    q=(c,e,a,b,w,p)
    v=analyze(*q)
    if good(v):
     ns+=1;nt+=int(v[5]>=2.4)
     best.append([q,v])
 total=math.prod(len(l)for l in [*dock,*usb,bleed])
 summary.append([label,total,cnt,ns,nt,sum(analyze(*q,back=270)[0]>0 for q,_ in best)])
 print(label,summary[-1])
 if best:
  for sortkey in [lambda t:min(t[1][0:2]),lambda t:min(t[1][3:5]),lambda t:-sum(m!=n for m,n in zip(t[0],ref)),lambda t: -t[1][8],lambda t:t[1][5]]:
   winner=max(best,key=sortkey)
   if winner[0]not in samples:samples.append(winner[0])
  print('best',max(best,key=lambda t:min(t[1][0:2])))
screen('既有阻值子集',[local,local],[local,local],local)
screen('近原分压低阻候选子集',[[15,16.2,18,19.1,20,21,22,23.7,24,24.9,25.5,27.4,30.1,31.6,33.2,35.7,39.2,42.2,47,51.1,56.2,60.4,62,68,100],[3.57,3.83,4.32,4.53,4.75,4.99,5.11,5.23,5.36,5.62,5.76,5.9,6.04,6.49,6.8,7.15,7.5,7.87,8.45,9.31,10,10.5,11,11.3,12,13.3,14.3,15,16.2,23.7]],[[20,21,22,23.2,23.7,24,24.3,24.9,25.5,27.4,28.7,30.1,31.6,33.2,35.7,39.2,42.2,47],[9.31,9.53,10,10.5,11,11.3,11.5,11.8,12,12.1,12.4,13.3,14.3,15,15.4,16.2,16.9,18.2,20,22]],[11,11.3,11.5,11.8,12,12.1,12.4,12.7,13,13.3,13.7,14,14.3,14.7,15,15.4,15.8,16.2])
out('联合筛查统计.csv',summary)
hdr=['R115k','R116k','R123k','R124k','R125k','R118k','最差释放mV','最差闭锁mV','最慢交越ms','单CC高阻另吸20µA余量µA','双CC低态余量µA','R118高态20µA时V','USB12V时9脚V压力','5.5V底座分压µA','5.5V无底座时USB检测分压µA','限定窗口符合','另吸2.5µA时释放mV','回灌增至270µA时释放mV','Q11等效500Ω时释放mV']
out('联合候选及失效边界.csv',[hdr]+[[*q,*analyze(*q),good(analyze(*q)),analyze(*q,extra=2.5)[0],analyze(*q,back=270)[0],analyze(*q,ron=.5)[0]]for q in samples])
