"""Read published AI16B D01 files and write fresh D02 results in a separate folder. Python 3.9+."""
import csv, json, pathlib, sys, hashlib, collections, itertools
D=pathlib.Path(sys.argv[1]); O=pathlib.Path(sys.argv[2]);O.mkdir(exist_ok=True,parents=True)
def need(x):
 if not x: raise ValueError('wrong baseline or regression')
def write(n,rr):
 with (O/(n+'.csv')).open('x',encoding='utf-8-sig',newline='') as w:csv.writer(w).writerows(rr)
def rows(n):
 p,=D.glob('06_*/AI16B_'+n+'.csv')
 with p.open(encoding='utf-8-sig')as f:return list(csv.reader(f))[1:]
def dev(name):
 z=json.loads((D/'checks'/(name+'.json')).read_bytes())
 return {c['props']['Designator']:(c['props'],{int(k) if k.isdigit() else k:v['net']for k,v in c['pinInfoMap'].items()})for c in z['net']['components'].values()}
db=dev('schExt16B')
for d,(p,n) in dev('schS2').items():need(n==db[d][1])
def R(i,sign=-1):
 p=db['R'+str(i)][0]
 return float(p['Value'].split('k')[0])*1000*(1+sign*float(p['Tolerance'][1:-1])/100)*(1+sign*float(p['Temperature Coefficient'][1:].split('ppm')[0])*0.0001)
def check(d,pairs):
 for k,v in pairs.items():need(db[d][1][k]==v)
for i,a,b in [(117,'CC_DUAL','BRIDGE_3V3'),(118,'TYPEC_OK_N','BRIDGE_3V3'),(108,'ACT_N','BRIDGE_3V3'),(125,'USB_FUSED','USB_BLEED'),(122,'CC_ACCEPT','GND')]:
 need(set(db['R'+str(i)][1].values())=={a,b})
check('U34',{3:'GND',5:'',7:'TYPEC_OK_N',11:'GND'});check('U35',{1:'TYPEC_OK_N',3:'BRIDGE_3V3',4:'CC_ACCEPT',6:'CC_DUAL'})
check('U24',{1:'CC_DUAL',2:'CC_DUAL',13:'CONFIG_N'});check('U4',{5:'EN2',6:'EN1'})
check('U3',{1:'USB_FUSED',3:'DOCK_REV',**{i:'INPUT_OR_RAW' for i in range(5,9)}})
need(db['R91'][0]['Populate']=='DNP')
steady=rows('双源静态792');need(len(steady)==792)
def f(row):
 v,w,ok,c1,c2,act,out,d,m=row
 dual=c1!='无'and c2!='无';y=not(dual or int(out));enable=int(ok)and (y or int(d))
 mode='掉电' if float(v)+float(w)==0 else '10'if enable else '11'
 need(m==mode)
 return dual
for row in steady:f(row)
old=max(float(r[3])for r in rows('挂起筛查'));need(old==1910.97)
q11=5.5e6/R(125);r117=3.366e6/R(117);d10=5.5e6*(1/R(87)-1/(R(87)+R(88)))
v=5.5e6;b=3.366e6
model={'R87+88':v/(R(87)+R(88)),'R93+94':v/(R(93)+R(94)),'R95+96':v/(R(95)+R(96)),'R15低':v/R(15),'R86+90+120':sum(b/R(i) for i in [86,90,120]),'R105+106':1.26882675e6/(R(105)+R(106)),'D+':b/(16.5e3*.95),'U3':308.2,'U12':230,'U4':50,'U21':216,'U23':15,'U24':200,'U25':27,'U32':1,'U33':59,'U2':.15,'D1':2.5,'R123+124':v/(R(123)+R(124)),'Q11关断':1,'R117':r117,'R121':v/(R(121)+95000),'U34':70,'桥侧假设项':b/1.1e6,'U35':10,'附加漏电假设':5,'EN1+2':2*v/(285000+R(207))}
need(round(sum(model.values()),2)==old)
write('01_加严底数重建',[['D01条件或元件','主轨有效CE低µA','性质']]+[[k,val,'原筛查模型，仅电阻按本版属性回算，IC数值非全温保证']for k,val in model.items()])
out=[['静态792数据序号','USB_V','DOCK_REV_V','CC1','CC2','ACT_N','OUT1','CC_DUAL','EN2_EN1','假设OUT1低态V','R117µA','R118µA','R108附加µA','Q11支路µA','D10正常压力µA','距2500µA','说明']]
for i,r in enumerate(steady,1):
 if r[0]!='5.5'or r[2]!='1'or r[-1]!='11':continue
 dual=f(r)
 for vol in [0,.4]:
  a=0 if dual else r117
  x=0 if int(r[6])else (3.366-vol)*1e6/R(118)
  z=0 if int(r[5])else b/R(108)
  q=q11 if float(r[1]) else 1
  total=old-r117+a+x+z-1+q
  out.append([i,r[0],r[1],r[3],r[4],r[5],r[6],int(dual),r[-1],vol,a,x,z,q,total,2500-total,'整桥计入USB，ACT_N低只作敏感性，未替换U21睡眠电流。双CC为故障或过渡假设'])
write('02_挂起条件分支',out)
cases=[r for r in out[1:]if r[2]=='4.5' and r[5:7]==['1','0'] and r[9]==.4]
need(len(cases)==9)
print('sum',sum(model.values()),len(out)-1,'branch',cases[0], 'max',cases[0][14]+.4e6/R(118),'d10',d10)
# Independent KCL solver on the OR node. Voltage at each source is the KCL table's effective upstream voltage.
p=rows('双源分流KCL');counts=collections.Counter();err=0
for t in p:
 u,w,r,s,i=map(float,t[:5]);i/=1000
 vo=max(u-r*i,w-s*i,(u/r+w/s-i)/(1/r+1/s))
 a=max(0,(u-vo)/r);d=max(0,(w-vo)/s)
 tag='共同'if min(a,d)>1e-10 else 'USB'if a>d else '底座'
 need(tag==t[8]);counts[tag]+=1;err=max(err,abs(vo-float(t[5])),abs(1000*a-float(t[6])),abs(1000*d-float(t[7])),abs(a+d-i)*1000)
need(err<1e-7 and len(p)==2970)
print(counts,err)
write('03_双源分流独立回算',[['组合总数','USB单供','底座单供','共同供电','分类差异','电压数值差V与电流数值差mA各项最大值的上界','限制'],[len(p),counts['USB'],counts['底座'],counts['共同'],0,err,'只核合路节点，R125、R87、R123等USB本地负载不随合路分流，真实反灌未测']])
import math
candidates=[['R118假设kΩ','RminΩ','RmaxΩ','3.366V低态VOL=0电流µA','低态VOL=0.4V电流µA','双CC双源余量µA','另叠D10短余量µA','3V高态达1.87V临界总吸漏µA','3V高态达2.4V临界总吸漏µA','10µA时高态V','15µA时高态V','20µA时高态V','20µA总吸漏10pF升至1.87V假设时间µs','双源正常单CC默认档另吸20µA余量µA','限制']]
for k in (10,27,33,39,47,56):
 lo=k*1000*.99*.99;hi=k*1000*1.01*1.01
 ma=b/lo;mb=(3.366-.4)*1e6/lo
 m=2500-(old-1+q11-r117+ma)
 h=lambda x:3-x*hi/1e6
 dt=-hi*1e-5*math.log(1-1.87/h(20)) if h(20)>1.87 else '无交越'
 candidates.append([k,lo,hi,ma,mb,m,m-d10,1.13e6/hi,.6e6/hi,h(10),h(15),h(20),dt,2500-(old-1+q11+20),'均假设±1%及±100ppm/℃、温差100℃。总吸漏含U34、U35和板级漏电。未包含非轨输入带来的U35附加电流'])
 print(k, *(round(n,3) if isinstance(n,float) else n for n in candidates[-1][3:13]))
write('04_R118电流与高态边界',candidates)
