"""Python 3.10+. Usage: python3 energy.py <D01> <new empty results folder>"""
from pathlib import Path
import csv,sys,json,math,itertools
if not __debug__:raise RuntimeError('assertions required')
d=Path(sys.argv[1]);o=Path(sys.argv[2]);o.mkdir(parents=True,exist_ok=True)
def emit(name,t):
 with (o/(name+'.csv')).open('x',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(t)
def read(x):
 v=json.loads((d/'checks'/(x+'.json')).read_bytes());assert v['pass'] and not v['drc']
 return {c['props']['Designator']:c for c in v['net']['components'].values()}
a=read('schS2');c=read('schExt16B')
nets={'U4':'TS_FIXED BAT BAT CE_CTRL EN2 EN1 INPUT_OK_N GND CHG_N VSYS VSYS ILIM CHG_IN TMR GND ISET GND','U5':'REG_IN REG_IN GND FB - VDD_3V17 SW_L2 GND SW_L1 REG_IN','U14':'TEMP_HOT_OK HOT_REF NTC_SENS GND COLD_REF NTC_SENS TEMP_COLD_OK VSYS','U31':'GND BAT BAT GND - GND SCL SDA GND','U8':'BL_OP GND BL_REF BL_SENSE VDD_3V17','J8':'BAT GND NTC_SENS','J7':'VDD_3V17 MOTOR_N - -','Q1':'BL_GATE BL_SENSE BL_K','Q3':'TEMP_HOT_OK CE_MID CE_CTRL','Q4':'TEMP_COLD_OK GND CE_MID','Q8':'MOTOR_G GND MOTOR_N','D4':'VDD_3V17 MOTOR_N','L1':'SW_L1 SW_L2'}
for ref,net in zip([15,16,17,18,23,24,25,26,33,34,35,37,38,75,76,77,78,79,80,83,84,85,100,109,206],['CE_CTRL CHG_IN','ISET GND','ILIM GND','TMR GND','VDD_3V17 FB','FB GND','VDD_3V17 SDA','VDD_3V17 SCL','BACKLIGHT BL_REF','BL_REF GND','BACKLIGHT GND','BL_OP BL_GATE','BL_SENSE GND','TS_FIXED GND','VSYS NTC_SENS','VSYS HOT_REF','HOT_REF GND','VSYS COLD_REF','COLD_REF GND','TEMP_HOT_OK GND','TEMP_COLD_OK GND','CE_CTRL GND','MOTOR_EN MOTOR_G','MOTOR_G GND','REG_IN VSYS']):nets['R'+str(ref)]=net
for ref,net in zip([7,8,10,11,12,55,201],['BAT','REG_IN','VSYS','VDD_3V17','VDD_3V17','NTC_SENS','BAT']):nets['C'+str(ref)]=net+' GND'
t=[['位号','型号','脚','库脚名','本机网络','外盘网络','核对范围']]
for ref,z in nets.items():
 for k in [a,c]:
  assert set(k[ref]['pinInfoMap'])==set(str(i+1)for i in range(len(z.split()))),ref
 for i,n in enumerate(z.split(),1):
  pins=[k[ref]['pinInfoMap'][str(i)]for k in [a,c]]
  assert all((p['net']or '-')==n for p in pins),ref
  t.append([ref,c[ref]['props'].get('Manufacturer Part',''),i,pins[0]['name'],n,n,'电路角色与复开网表，空脚为短横，未核实物方向'])
assert c['D4']['pinInfoMap']['1']['name']=='K' and c['D4']['pinInfoMap']['2']['name']=='A'
for k in [a,c]:
 assert k['U30']['pinInfoMap']['7']['net']=='MOTOR_EN' and k['U30']['pinInfoMap']['11']['net']=='BACKLIGHT' and k['J5']['pinInfoMap']['1']['net']=='BL_K' and k['J5']['pinInfoMap']['2']['net']=='VSYS'
print('refs',len(nets),'pins',len(t)-1);emit('01_供电与执行器逐脚',t)
def val(ref):
 x=c[ref]['props']['Value'];assert x==a[ref]['props']['Value']
 return next(float(x[:-len(end)])*m for end,m in [('kΩ',1000),('Ω',1),('uF',1e-6),('nF',1e-9)]if x.endswith(end))
def r(i,s=0):
 ref='R'+str(i);p=c[ref]['props'];tol=float(p['Tolerance'][1:-1])/100;tc=float(p['Temperature Coefficient'].split('ppm')[0][1:])*1e-6
 return val(ref)*(1+s*tol)*(1+s*tc*100)
def cut(x,v,q):
 rh,rl=(77,78)if x=='热'else(79,80)
 return [(r(76,p)*z/(1-z),z)for p,b,e,h in itertools.product(q,repeat=4) for z in [r(rl,e)/(r(rh,b)+r(rl,e))+h*.015/v]]
def temp(R,b):return 1/(1/298.15+math.log(R/10000)/b)-273.15
t=[['VSYS_V','边界','阈阻最小Ω','标称Ω','阈阻最大Ω','假定B_K','低温端℃','标称℃','高温端℃','说明']]
for v,x,b in itertools.product([3.,3.7,4.4],['热','冷'],[3435,3950]):
 y=[u[0]for u in cut(x,v,(-1,1))];nom=cut(x,v,[0])[0][0]
 t.append([v,x,min(y),nom,max(y),b,temp(max(y),b),temp(nom,b),temp(min(y),b),'10k@25℃无误差的B模型，阻差与100℃温差叠加，比较端另偏±15mV，未计线束或自热'])
print('NTC',t[1:5]);emit('02_NTC阈阻及假设温度',t)
t=[['VSYS_V','终端Ω_空为开路','节点终值比例','到热侧时间ms','到冷侧时间ms','两端通过交集长度ms','稳态允许','性质']]
for v in [3.,3.7,4.4]:
 for rt in [0,3500,5600,10000,22000,25000,47000,math.inf]:
  g=1 if math.isinf(rt)else rt/(r(76)+rt);tau=val('C55')*r(76)*g*1000
  def cross(z):return -tau*math.log1p(-z/g)if z<g else None
  lo,hi=(cut(x,v,[0])[0][1]for x in ['热','冷'])
  h=cross(lo);s=cross(hi)
  t.append([v,'' if math.isinf(rt)else rt,g,h,s,s-h if s else ('进入后持续'if h else 0),lo<g<hi,'初值零，阶跃后仅算理想比较输入。等于阈值不下判据'if g not in (lo,hi)else'临界，比较器偏差和迟滞决定'])
  if g in (lo,hi):t[-1][-3:-1]=['临界','临界']
print('OPEN',t[-1]);emit('03_温感上升穿窗',t)
t=[['VSYS_V','NTC_Ω','R76及NTC_µA','热参考µA','冷参考µA','输出下拉µA','五支路合计µA','说明']]
for v,rt in itertools.product([3.,3.7,4.4],[0,10000,47000,math.inf]):
 y=[v/(r(76)+rt),v/(r(77)+r(78)),v/(r(79)+r(80)),v/r(83)*(rt>cut('热',v,[0])[0][0])+v/r(84)*(rt<cut('冷',v,[0])[0][0])]
 t.append([v,'开路'if math.isinf(rt)else rt,*[i*1e6 for i in y],sum(y)*1e6,'假设高态到轨且未计IC耗流，归VSYS，禁止直接换算USB电流'])
print('idle',t[6]);emit('04_温保支路静耗',t)
t=[['工况','驱动高电平V','运放等效偏移mV','参考V','背光目标mA','R38损耗mW','说明']]
rd=1/(1/r(35)+1/(r(33)+r(34)))
reset=3.17*rd/(100000+rd)
for v,x0 in itertools.product([0.,reset,.095,2.4,3.0,3.17,3.3],[-2.,0.,2.]):
 for k in [-1,0,1]:
  z=v*r(34,k)/(r(33,-k)+r(34,k));i=max(0,z+x0*.001)/r(38,-k)
  t.append([['目标偏低','标称','目标偏高'][1+k],v,x0,z,1000*i,i*i*r(38,-k)*1000,'假设可稳压及压差足够。0.0898V为弱上拉标称，0.095V为对照，±2mV仅筛查'])
print('BL',t[50]);emit('05_背光目标电流',t)
t=[['对象','下沿','标称','上沿','单位','依据']]
for name,scale in [('预充计时',1),('充电计时',10)]:
 t.append([name,*[scale*r(18,s)/1000*k/3600 for s,k in [(-1,36),(0,48),(1,60)]],'小时','未计安全计时减速、暂停或重置'])
for p,l,ref in [(35,'背光启动',33),(109,'马达启动',100)]:
 for pull in [50000,100000,150000]:
  rd=1/(1/r(p)+1/(r(33)+r(34)))if p==35 else r(109);z=rd+pull+(0 if p==35 else r(100))
  t.append([l+'弱上拉'+str(pull)+'Ω',*[v*rd/z for v in [3.,3.17,3.3]],'V','背光为U30.11，马达为Q8栅。50k与150k为扰动，100k为典型'])
for ref,minimum in [('C8',4),('C11+C12',7)]:
 u=sum(val(k)for k in ref.split('+'))*1e6
 t.append([ref,minimum,u,'','µF','最低有效保留比例%.3f%%，须核容差、温度和直流偏压'%(minimum*100/u)])
t.append(['L1',.37,.47,.57,'µH','有效范围，若初始-20%%，余下允许下降%.3f%%'%(100*(1-.37/(.47*.8)))])
print('details',t);emit('06_计时启动与有效量',t)
