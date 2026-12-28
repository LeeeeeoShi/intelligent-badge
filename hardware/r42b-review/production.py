from pathlib import Path as P
import json,math,hashlib,os,csv,re,collections,itertools,xml.etree.ElementTree as ET
import shapely as sh
from shapely.affinity import rotate,translate
def rd(f):return json.loads(P(f).read_text())
def get(name):return rd('审查/'+name+'.json')
def rows(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
def save(f,keys,data):
 f=P(f);f.parent.mkdir(exist_ok=True,parents=True)
 with f.open('w',encoding='utf-8-sig',newline='')as a:
  w=csv.writer(a);w.writerow(keys.split());w.writerows(data)
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
def geom(x):return sh.union_all([sh.make_valid(sh.Polygon(a,h))for a,h in x])
def paste(f):
 ap={};ref='';path=None
 for line in f.read_text().splitlines():
  if m:=re.fullmatch(r'%ADD(\d+)(\w+),(.+)\*%',line):
   j,k,v=m.groups();v=list(map(float,v.split('X')));w=v[0];h=v[1] if len(v)>1 else w
   if k=='C':a=sh.Point(0,0).buffer(w/2,quad_segs=96)
   elif k in ('R','RotRect'):a=rotate(sh.box(-w/2,-h/2,w/2,h/2),v[2] if len(v)>2 else 0,origin=(0,0))
   elif k=='O':
    x=max(0,(w-h)/2);y=max(0,(h-w)/2);a=sh.LineString([(-x,-y),(x,y)]).buffer(min(w,h)/2,quad_segs=96)
   elif k=='RoundRect':a=rotate(sh.Polygon(list(zip(v[1:-1:2],v[2:-1:2]))).buffer(w,quad_segs=96),v[-1],origin=(0,0))
   elif k.startswith('Outline'):a=rotate(sh.Polygon(list(zip(v[:-1:2],v[1:-1:2]))),v[-1],origin=(0,0))
   else:raise ValueError(k)
   ap[j]=a
  if m:=re.match(r'%TO.C,([^*]+)',line):ref=m[1]
  if m:=re.fullmatch(r'D(\d+)\*',line):num=m[1]
  if line=='G36*':path=[]
  if line=='G37*':yield ref,sh.Polygon(path);path=None
  if m:=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',line):
   x,y=int(m[1])/1e6,int(m[2])/1e6
   if m[3]=='3':yield ref,translate(ap[num],x,y)
   else:assert path is not None;path.append((x,y))
  elif line.startswith('X'):raise ValueError(line)
def nets(f):
 return {(v.attrib['ref'],v.attrib['pin']):n.attrib['name'] for n in ET.parse(f).findall('nets/net')for v in n.findall('node')}
def run(n):
 d=get(n);a=P('工程')/n;b=P('审查')/n;e=P('坐标采购')/n;h=sha(a/(n+'.kicad_pcb')); assert h==d['hash']
 fp=d['fp'];pp=d['pads'];bo=rows(a/'位号BOM.csv');bom={i['位号']:i for i in bo};pos={r['Ref']:r for r in rows(b/'位置.csv')}; assert len(bom)==len(bo)
 assert {k for k,v in fp.items()if not v[-1]}==set(pos)
 assert set(pos)=={k for k,r in bom.items() if int(r['单台']) and k!='J2'}
 assert nets(b/'nets.xml')==nets(a/'net.xml')
 print(n,h[:12],len(pos),len(fp),len(nets(b/'nets.xml')))
 ix=[];pins=[];coords=[];buy=[];excl=[];dots=[]
 for k,(side,x,y,rot,pkg,val,ex) in sorted(fp.items()):
  v=bom.get(k,{})
  if v:assert v['面']==side and v['封装'].split(':')[-1]==pkg and int(v['单台'])*20==int(v['20台']),k
  else:assert k in ['H1','H2']
  mode='贴装' if not ex else '通孔另装' if k=='J2' else '机械孔' if k in ['H1','H2'] else '板上焊盘'
  ix.append([k,mode,side,x,y,rot,pkg,val,h])
  if ex:excl.append(ix[-1])
  else:
   p=pos[k];assert p['Package']==pkg and p['Side']=={'F':'top','B':'bottom'}[side] and max(abs(float(p[u])-v1) for u,v1 in zip(['PosX','PosY','Rot'],[x,-y,rot]))<1e-6
   coords.append([k,v['采购型号'],pkg,side,x,-y,rot,x,y,h])
  if v and int(v['单台']):buy.append([k,mode,v['采购型号'],v['立创'],v['单台'],v['20台'],v['说明'],h])
 assert len(buy)==sum(bool(int(v['单台']))for v in bo)
 save(e/'贴装.csv','位号 型号 封装 面 POS_X POS_Y 旋转deg KiCad_X KiCad_Y SHA256',coords)
 save(e/'采购.csv','位号 工序 型号 料号 单台 二十台 说明 SHA256',buy)
 for f,m in [('位号索引',ix),('非机贴',excl)]:save(e/(f+'.csv'),'位号 类别 面 X Y 角度 封装 值 SHA256',m)
 xml=nets(b/'nets.xml');bad=[];matched=set()
 for k,num,net,i,x,y,w,l,ang,g,mask in pp:
  if not num:continue
  q=xml.get((k,num))
  pins.append([k,num,net,i,x,y,w,l,ang,q])
  if q==net:matched.add((k,num))
  elif net and not net.startswith('unconnected-'):bad.append((k,num,net,q))
 print('BOM',len(buy),'pad mismatches',len(bad),bad[:3],'not matched',len(set(xml)-matched),list(set(xml)-matched)[:4])
 save(e/'焊盘网络.csv','位号 引脚 网络 层序 X Y 局部宽 局部高 角度 网表',pins)
 for s,x,y in d['dots']:
  z=sorted((math.dist([x,y],[p[4],p[5]]),p[0],p[1])for p in pp if p[3]==(0 if s=='F' else (3 if n=='Pro21_c50' else 1)))
  dots.append([s,x,y,*z[0],z[1][0]-z[0][0]])
 print('dots',len(dots),[z[4:6]for z in dots if z[5]!='1'])
 save(e/'圆点指向.csv','面 X Y 中心距 位号 脚号 距离优势',dots)
 holes=[];tools={}
 for l in (b/(n+'.drl')).read_text().splitlines():
  if l.startswith('T')and 'C'in l:k,r=l.split('C');tools[k]=float(r)
  elif l.startswith('T'):dia=tools[l]
  elif l.startswith('X'):x,y=l[1:].split('Y');holes.append([float(x),-float(y),dia])
 pool=holes[:];aps=[]
 for side,suf in [('F','gtp'),('B','gbp')]:
  for ref,shape in paste(next(b.glob('*.'+suf))):
   aps.append((ref,side,sh.affinity.scale(shape,1,-1,origin=(0,0))))
 cut=[]
 for x,y,dia,k,kind in d['holes']:
  choices=[q for q in pool if abs(q[0]-x)<.000501 and abs(q[1]-y)<.000501 and q[2]==dia]
  assert len(choices)==1;u,v,_=choices[0];pool.remove(choices[0])
  gap,ref,sd=min((a.distance(sh.Point(u,v))-dia/2,r,s)for r,s,a in aps)
  cut.append([kind,k,x,y,dia,u,v,gap,ref,sd])
 assert not pool
 save(e/'孔与膏窗.csv','类型 标识 X Y 孔径 导出X 导出Y 最近窗净距 位号 面',sorted(cut,key=lambda z:z[7]))
 print('apertures',len(aps),'holes',len(cut),'nearest',min(cut,key=lambda z:z[7]))
 print('missing paste',set(pos)-{x[0]for x in aps},'extra',set(x[0]for x in aps)-set(pos))
 st=[]
 for j,(r,s,a1) in enumerate(aps):
  x,y=a1.centroid.coords[0]
  g1=min((a1.distance(b1)for ii,(r2,s2,b1)in enumerate(aps)if s==s2 and ii!=j),default=-1)
  dh=min(a1.distance(sh.Point(u,v))-dia/2 for u,v,dia in holes)
  st.append([r,s,x,y,a1.area,a1.length,g1,dh,*[a1.area/a1.length/t for t in (.08,.10,.12)],a1.area/a1.length/.66])
 save(e/'钢网逐窗.csv','位号 面 X Y 面积 周长 同面最近桥宽 孔边距 AR080 AR100 AR120 AR066厚度上界',st)
 print('J5',collections.Counter((round(v[4],4),round(v[6],4),round(v[9],4),round(v[11],4))for v in st if v[0]=='J5'),'minAR',min((z[9],z[0])for z in st))
 tp=[]
 for k,num,net,i,x,y,w,l,ang,g,mask in pp:
  if k.startswith('TP'):
   assert not mask and k not in pos and w==l
   gap,hn=min((math.dist([x,y],[u,v])-dia/2-w/2,ref)for u,v,dia,ref,typ in d['holes'])
   blocked=n=='Pro21_c50' and i==0 and sh.box(80.4,78.9,110.6,121.1).distance(sh.Point(x,y))<=w/2
   tp.append([k,net,fp[k][0],x,y,w,gap,hn,'装前测' if blocked else '待夹具核实',h])
 save(e/'测点.csv','位号 网络 面 X Y 直径 孔边距 最近孔 工序 SHA256',tp);print('TP',len(tp),sum(x[-2]=='装前测' for x in tp))
 return buy
if __name__=='__main__':
 buy=[]
 for n in ('Pro21_c50','Link51'):buy.extend([[n,*r]for r in run(n)])
 save('坐标采购/合并采购明细.csv','工程 位号 工序 型号 料号 单台 二十台 说明 SHA256',buy)
