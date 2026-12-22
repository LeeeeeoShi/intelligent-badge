"""Read-only KiCad XML inputs. Writes derived engineering tables. Python 3 standard library."""
from pathlib import Path
import math,csv,xml.etree.ElementTree as ET,itertools,re,hashlib
d=Path(__file__).resolve().parent
tr=ET.parse(d/'net.xml')
val={i.get('ref'):i.findtext('value')for i in tr.findall('./components/comp')}
pin={x.get('ref')+'.'+x.get('pin'):i.get('name') for i in tr.findall('./nets/net') for x in i.findall('node')}
for r,names in {
'U7':'LCD_2V8 unconnected-(U7-NC-Pad2) GND VDD_3V17 unconnected-(U7-NC-Pad5) VDD_3V17 GND',
'U14':'TEMP_HOT_OK HOT_REF NTC_SENS GND COLD_REF NTC_SENS TEMP_COLD_OK VSYS',
'U5':'VSYS VSYS GND FB unconnected-(U5-PG-Pad5) VDD_3V17 SW_L2 GND SW_L1 VSYS',
'U8':'BL_OP GND BL_REF BL_SENSE VDD_3V17',
'R33':'BACKLIGHT BL_REF','R34':'BL_REF GND','R38':'BL_SENSE GND','C62':'VDD_3V17 GND','C16':'LCD_2V8 GND',
'R76':'VSYS NTC_SENS','R77':'VSYS HOT_REF','R78':'HOT_REF GND','R79':'VSYS COLD_REF','R80':'COLD_REF GND',
'Q3':'TEMP_HOT_OK CE_MID CE_CTRL','Q4':'TEMP_COLD_OK GND CE_MID','R15':'CE_CTRL CHG_IN','R85':'CE_CTRL GND',
'R16':'ISET GND','R17':'ILIM GND','R18':'TMR GND','R23':'VDD_3V17 FB','R24':'FB GND','C55':'NTC_SENS GND'}.items():
 for i,s in enumerate(names.split(),1):
  k=f'{r}.{i}';assert pin[k]==s,(k,pin[k],s)
assert pin['J5.11']==pin['J5.12']=='LCD_2V8' and val['U7']=='TLV75528PDRVR'
def R(i):
 v=val['R'+str(i)].upper().split()[0]
 if 'K' in v:return 1000*float(v[:-1] if v.endswith('K') else v.replace('K','.'))
 return float(v.replace('R','.'))
def save(n,h,z):
 with open(d/n,'w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(z)
def rnd(x):return round(x,5)
def inv(i,lo,typ,hi):return [lo/(R(i)*1.01),typ/R(i),hi/(R(i)*.99)]
iset=inv(16,797,890,975);ilim=inv(17,1330,1525,1720);pre=inv(16,70,88,106)
sec=[a*b*R(18)/1000 for a,b in zip((36,48,60),(.99,1,1.01))]
v=[.5*(1+p*.01)*(1+R(23)*(1+p*.001)/R(24)/(1-p*.001))+p*1e-7*R(23)*(1+p*.001)for p in (-1,0,1)]
def bl(r,x,p,err=.005):
 return 1000*(x/(1+R(33)*(1-.01*p)/(r*(1+.01*p)))+p*err)/(R(38)*(1-.01*p))
rows=[]
def add(n,u,x,note):rows.append([n,u,*map(rnd,x),note])
for name,data in [('U4快充设定',iset),('U4预充设定',pre),('U4输入限流',ilim)]:add(name,'mA',[q*1000 for q in data],'系数极限和1%阻值，非端口实测')
add('预充计时','min',[q/60 for q in sec],'动态延时前')
add('快充计时','h',[q/360 for q in sec],'动态延时前')
add('U5稳态电压筛查','V',v,'PWM，FB±1%，电阻±0.1%，偏流按双向100nA筛查，不含温漂和纹波')
for r,name in [(4700,'C44'),(R(34),'C45')]:
 add(name+'背光','mA',[bl(r,x,p)for p,x in zip((-1,0,1),v)],'假设IO高电平等于供电，1%阻值、额外±5mV误差，不含瞬态')
add('U7额定输出示例','V',[2.772,2.8,2.828],'仅数据表±1%测试条件，实际供电低于该测试点')
add('温控截止CE','V',[(u/R(15)/a-11e-6)/(1/R(15)/a+1/R(85)/b) for u,a,b in [(4.35,1.01,.99),(5,1,1),(5.25,.99,1.01)]],'三组样例，假设关断合计漏流11µA，非器件最坏保证')
save('电源预算.csv','项目 单位 低端或工况一 典型或工况二 高端或工况三 适用条件',rows)
for x in rows:print(x[:5])
assert bl(4700,v[1],1,0)>80 and bl(R(34),v[2],1)<80
batch=[]
for beta in (3435,3950):
 for name,rt,rb in [('冷',R(79),R(80)),('热',R(77),R(78))]:
  def t(a,b,c,e,f,off):
   y=b*rb/(a*rt+b*rb)+off
   rr=R(76)*c*y/(1-y)
   return 1/(1/298.15+math.log(rr/(1e4*e))/(beta*f))-273.15
  z=[t(*k) for k in itertools.product(*[(.99,1.01)]*5,(-.033/3,.033/3))]
  batch.append([beta,name,rnd(t(1,1,1,1,1,0)),rnd(min(z)),rnd(max(z)),'R25=10k，B和阻值各±1%，VSYS≥3V，±33mV筛查'])
save('温控估算.csv','B值假设 边界 标称℃ 偏低℃ 偏高℃ 条件',batch)
print(batch)
assert val['C55']=='100n'
print('NTC开路线性元件理想电源阶跃时穿越许可区间 ms',R(76)*1e-4*math.log((1-R(78)/(R(77)+R(78)))/(1-R(80)/(R(79)+R(80)))))
with (d/'qspi_bus.csv').open(encoding='utf-8-sig')as stream:data=list(csv.reader(stream))[1:6]
assert [q[0] for q in data]==['SCK','D0','D1','D2','D3']
batch=[]
for mhz in (10,20,25,30,40,50):
 for q in data[1:]:
  gap=abs(float(q[4]))*.007
  batch.append([mhz,q[0],q[4],rnd(gap),rnd(500/mhz-10),rnd(500/mhz-10-gap-4.5),'仅筛查。未含主控、占空比、FPC、换层和反射'])
save('QSPI时序筛查.csv','MHz 组 长差mm 长差估计ns 半周期扣10ns后ns 再扣线差和4.5ns后ns 限制',batch)
print('PCB SHA256',hashlib.sha256((d/'Pro21_c48.kicad_pcb').read_bytes()).hexdigest())
