from production import *
import numpy as np
from math import hypot,pi

d=get('Pro21_c50')
for n in ['Pro21_c50','Link51']:
 b=P('审查')/n; f=P('工程')/n;g=get(n)
 for j in ['erc','input','refill','saved']:
  p=rd(b/(j+'.json'));vv=p.get('violations',[])+[w for x in p.get('sheets',[])for w in x['violations']]
  print(n,j,len(vv),*[len(p.get(k,[])) for k in ('ignored_checks','schematic_parity','unconnected_items')])
  assert not vv and all(not p.get(k)for k in ('ignored_checks','schematic_parity','unconnected_items'))
 for name in [n+x for x in ['.kicad_pcb','.kicad_sch','.kicad_pro','.kicad_dru']]:
  if (f/name).is_file():assert sha(f/name)==rd('baseline.json')[str(f/name)],name
 # All four original copper layer dimensions use the board coordinate system
 s=(f/(n+'.kicad_pcb')).read_text();stack=s.split('(setup',1)[1].split('(pad_to_mask_clearance',1)[0].split('(plot_params')[0][:2100]
 th=re.findall(r'\(layer "([^"]+)"\s*\(type "[^"]+"\)\s*\(thickness ([0-9.]+)\)',stack)
 print('stack',n,th,sum(float(v) for k,v in th))
 save(b/'叠层.csv','名称 厚度mm',th)
 tp=[]
 for ref,num,net,l,x,y,w,h,theta,pol,a in g['pads']:
  if not ref.startswith('TP'):continue
  point=sh.Point(x,y);limits=[]
  for k,no,m,i,u,v,_,_,_,gg,_ in g['pads']:
   if k!=ref and l==i and m!=net:limits.append((geom(gg).distance(point),k+'.'+no))
  for uid,(m,i,x1,y1,x2,y2,bw) in g['tracks'].items():
   if m!=net and l==i:limits.append((sh.LineString([(x1,y1),(x2,y2)]).distance(point)-bw/2,uid))
  for uid,(m,u,v,diam,dr) in g['vias'].items():
   if m!=net:limits.append((math.hypot(u-x,v-y)-diam/2,uid))
  for i,m,gg in g['fills']:
   if m!=net and l==i:limits.append((geom(gg).distance(point),'填铜'+m))
  radius,which=min(limits);tp.append([ref,net,w,radius-w/2,which,min(w,2*radius),min(w,2*radius)-.20,len(set((p[0],p[1])for p in g['pads'] if p[2]==net))])
 save(b/'探针限界.csv','位号 网络 盘径 最近异网或无网铜净距 对象 导电头外径上限无偏差 单边偏差0.10情景直径上界 同网引脚数',tp)
 print('min probe',min(tp,key=lambda a:a[3])[:5])
def tr(prefix):return next(v for k,v in d['tracks'].items()if k.startswith(prefix))
u,v=[np.subtract(q[4:6],q[2:4])for q in [tr('7f323239'),tr('c49cead6')]]
print('D06',math.degrees(math.acos(abs(u@v)/np.linalg.norm(u)/np.linalg.norm(v))),np.linalg.norm(u),tr('7f323239')[-1])
for k,v in [('GND','GND')]:
 a=[x[0] for x in d['pads'] if x[2]==v]
groups=collections.defaultdict(list)
for v in rows('工程/Pro21_c50/位号BOM.csv'):
 k=v['位号']
 if re.fullmatch('[RC][0-9]+',k):groups[(v['采购型号'],v['面'],v['封装'])].append((k,d['fp'][k][3]%180))
mix=[[a,b,c,str(g)] for (a,b,c),g in groups.items() if len(set(x[1]for x in g))>1];print('mix',len(mix));save('审查/阻容轴向.csv','MPN 面 封装 位号角度',mix)
strokes=[];ap={}
for line in next(P('审查/Pro21_c50').glob('*.gto')).read_text().splitlines():
 if m:=re.fullmatch(r'%ADD(\d+)C,([\d.]+)\*%',line):ap[m[1]]=float(m[2])/2
 if m:=re.fullmatch(r'D(\d+)\*',line):rad=ap[m[1]]
 if m:=re.fullmatch(r'X(\d+)Y-(\d+)D0([12])\*',line):
  q=[int(v)*1e-6 for v in m.groups()[:2]]
  if m[3]=='1' and 103.30<q[0]<106 and 120.88<q[1]<122.16:strokes.append(sh.LineString([prev,q]).buffer(rad,quad_segs=128))
  prev=q
gg=sh.union_all(strokes);print('D05',len(strokes),sorted([(gg.distance(geom(x[9])),x[0],x[1])for x in d['pads']if x[3]==0])[:3])
# J5 pinout and thermal margin.
ps=sorted((int(x[1]),x)for x in d['pads'] if x[0]=='J5' and x[1].isdigit())
nom='K A SDA0 SDA1 SDA2 SDA3 CS SCL NC RST IOVCC VCC GND TP_INT TP_SDA TP_SCL TP_RST TP_VCC'.split()
save('审查/J5逐针.csv','针 屏图11页 PCB KiCadX KiCadY 分类',[[i,nom[i-1],p[2],p[4],p[5],'图10冲突按11页NC' if i==9 else '触控未接' if i>=14 else '核对实物触面'] for i,p in ps])
assert all(abs(p[4]-ps[0][1][4]-(i-1)*.5)<1e-6 for i,p in ps)
windows=[(ref,sh.affinity.scale(pol,1,-1,origin=(0,0)))for ref,pol in paste(next(P('审查/Pro21_c50').glob('*.gtp')))]
jj=[];other=sh.union_all([pol for ref,pol in windows if ref!='J5'])
for ref,pol in windows:
 if ref!='J5':continue
 pad=min([p for p in d['pads']if p[0]=='J5'],key=lambda p:math.dist(p[4:6],pol.centroid.coords[0]))
 x,y=pol.centroid.coords[0];cu=geom(pad[9]);assert cu.covers(pol)
 jj.append([pad[1],x,y,x-pad[4],y-pad[5],cu.boundary.distance(pol),other.distance(pol),pol.area,pol.area*.10,pol.area*.08])
save('审查/J5钢网复算.csv','Pin 窗X 窗Y X偏 Y偏 窗到本盘边 到他件窗 面积 T100理论体积 T080理论体积',jj)
print('J5',len(jj),min(r[6] for r in jj),min(r[5]for r in jj))
for n in ('Pro21_c50','Link51'):
 r=rows('坐标采购/'+n+'/钢网逐窗.csv')
 print(n,'lowAR',collections.Counter(x['位号']for x in r if float(x['AR100'])<.66),'minbridge',min((float(x['同面最近桥宽']),x['位号'])for x in r))
for k in ('J9','J10'):
 def by(n):return {p[1]:p[2] for p in get(n)['pads'] if p[0]==k}
 assert by('Pro21_c50')==by('Link51')
print('J9/J10 network parity')
for i in ['U1','ENC1','SW1','J2','J5','J3']:
 print(i,d['fp'][i][:6])
