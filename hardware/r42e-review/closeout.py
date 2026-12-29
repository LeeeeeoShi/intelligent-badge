from production import *
out=P('坐标采购')
d=get('Pro21_c50');link=get('Link51')
def ps(b,k,p):
 q=[v for v in b['pads'] if v[0]==k and v[1]==str(p)];assert len({r[2] for r in q})==1;return q[0]
meas=[]
for ref,count,kind in [('J2',6,'磁吸对座，按供方配合面图确认'),('J3',3,'电池线，J8禁双接'),('J8',3,'预留不装'),('J6',2,'差分扬声器'),('J7',2,'电机'),('J9',6,'Link51同号'),('J10',2,'Link51同号'),('ENC1','ABC','右上连续拨轮'),('SW1',2,'右下独立长键')]:
 for i in range(1,count+1) if isinstance(count,int) else count:
  p=ps(d,ref,i);m=ps(link,ref,i) if ref in ('J9','J10')else None
  if m:assert p[2]==m[2]
  meas.append([ref,i,p[2],d['fp'][ref][0],*p[4:6],*(m[4:6] if m else ['','']),kind])
save(out/'接口表.csv','位号 脚号 网络 主板面 主X 主Y LinkX LinkY 备注',meas)
save(out/'外配核对_不重复计数.csv','关联件 配套 对应数量 状态',[
['J2','0615240400 不带耳公座，每对含一公一母','1/套','与母座成对核价，若套购不得重复计算'],
['J3','SHR-03V-S-B候选，带保护及NTC电芯','1','J8不接，待极性和压接图'],
['J5','HD21023C18 18P 屏尾','1','仅核显示，触控引脚悬空，需屏版次'],
['J6/J7','ACHR-02V-S候选与独立喇叭、电机线','各1','防互插、线径、极性待配线图'],
['J9/J10','Link51 焊线 6+2','1组','非拨轮转接，未定长度、线径和拉力'],
['ENC1/SW1','轮、帽、推杆及限位导向','各1','待壳图及传力结构'],
['J2','绝缘垫条 13.8×0.6 含胶厚0.38±0.01','2','必须随装配核对，J2出脚和焊高由装配厂核定'],
['SD1','Amphenol GTFH08131YHR 翻盖座，8 信号盘及 4 固定盘','1组已计入板料','标准表贴件，已计入主板，禁重复采购或回装加高件'],
['U29','声孔套 外径2.10 内径1.40，待核材料及压缩','1','挤压、密封、声损未测'],
['NFC1','图外选配','0','不含在板料内']])
buy=rows(out/'合并采购明细.csv');c=collections.defaultdict(list)
for r in buy:c[r['工序'],r['型号'],r['料号']].append(r['工程']+'/'+r['位号'])
assert sum(map(len,c.values()))==180
save(out/'按料汇总.csv','工序 型号 料号 一套 二十套 位号',[[*k,len(v),len(v)*20,' '.join(v)]for k,v in sorted(c.items())])
print('source',len(c),[k for k in c if not k[2]])
check=[
 ('静态显示','J5.2 J5.11 J5.12 TP2.1 TP7.1 TP1.1','固定亮度及静态画面，基线屏灭，单屏需FPC隔离转接'),
 ('动画','J5.3 J5.7 J5.8 TP28.1 TP7.1 TP1.1','对照静态同亮度，记录帧率和读卡活动'),
 ('传感器','U6.5 U6.8 U6.10 U6.12 U29.5 TP23.1 TP24.1','分开IMU和拾音，记录采样率，不能由共轨差分声称芯片独立电流'),
 ('振动','J7.1 J7.2 TP15.1 TP1.1','电机转接串测，保留驱动和回路，记录启动峰及占空比'),
 ('音频','U28.7 U28.8 U28.9 U28.10 J6.1 J6.2 TP1.1','给定负载和幅度，差分看输出，不能把任意一端接地'),
 ('无线','U1.2 TP19.1 TP1.1','固定链路、信道、发射占空，按整机对照法，记录峰值与压降'),
 ('保护与输入','U4.1 U4.4 J3.3 TP8.1 TP36.1 TP9.1 TP5.1 TP4.1 TP37.1 TP12.1 TP13.1','对照电源树逐一审查 USB、底座、温保与互锁，限值、治具及保护条件未定禁止上电测试')]
for m,v,notes in check:
 for a in v.split():
  r,i=a.split('.')
  if r.startswith('TP'):print(r,sorted(set(q[1]for q in d['pads'] if q[0]==r))) if r=='TP1' else None
tp=lambda r:next(q for q in d['pads'] if q[0]==r)
def locate(e):
 r,i=e.split('.');p=tp(r)if r.startswith('TP')else ps(d,r,i)
 return f'{r if r.startswith("TP")else e}={p[2]}({p[4]},{p[5]})'
save('审查/H02模式.csv','工况 观察点 主测量 回参条件 记录号 电压 平均电流 峰值电流 积分电量 时长',[[m,' '.join(map(locate,v.split())),'已批准夹具在J3.1串测，TP10对TP3仅测电压，保留NTC'if j<6 else '输入侧独立测量',notes,*['']*6]for j,(m,v,notes) in enumerate(check)])
# dimensional ranges, scenarios and residual web. assumptions, not changes to fab data.
dim=[]
for key,nom in [('ENC1主体X',3),('ENC1主体Y',3),('ENC1定位孔直径',.62)]:
 for tag,bias,e in [('整尺寸±0.20',0,.2),('整尺寸±0.10',0,.1),('单向0到+0.10',.05,.05),('居中±0.02假设',.05,.02)]:
  dim.append([key,nom,nom+.1,tag,nom+bias-e,nom+bias+e,bias-e,.1-bias-e,(bias+e)/2,'越界' if e>.05 else '临界' if e==.05 else '几何候选'])
save('审查/S01尺寸.csv','量 图下 图上 整尺寸情景 下极 上极 下余 上余 居中时每边最大扩张 判定',dim)
save('审查/S01加工.csv','对象 单位 设计或量测 限界或须确认',[
['主板','mm','八层候选，铜与介质名义合计1.0000，阻焊描述2×0.0152','成品厚口径、压合及铜厚公差'],['Link51','mm','0.8，双面，未指定堆叠','回传介质铜厚阻焊及成品极值'],
['主板孔','mm','409×0.30 VIA，7×0.85 PTH，NPTH各2×1.8/0.62/0.65','钻后/镀后、套准、两面盖油及偏钻'],
['Link51孔','mm','34×0.30 VIA','同上，盖油非塞孔'],
['R103','mm','(0.55−0.30)/2=0.125','最小环宽=0.125−钻偏−孔半径正差−单边蚀损'],
['常规过孔','mm','(0.56−0.30)/2=0.13','按0.13同式'],['J2','mm','(1.30−0.85)/2=0.225','0.85成品假设对0.75最大脚径向仅0.05，含位置度和六孔累积'],
['C50.1','mm','0.120729','若要求成品≥0.120，两铜合计扩张预算仅0.000729，不能直接当量产承诺'],
['ENC1 R','mm','0.30上限','刀径/2+半径正误差≤0.30；Ø0.5假设仅余0.05。另核两处R0.5耳'],
['槽边薄壁','mm','0.804367','居中+0.05±0.02朝外最多0.035，余0.769367再减外形和相对定位误差，须承诺剩余板桥'],
['W4铜距','mm','0.300497','若成品要求≥0.30仅余0.000497，轮廓偏移和铜扩张合计须受控'],
['U29.3','mm','0.104706','偏位+孔半径涨量+开窗外扩+印刷扩展必须小于此值']])
