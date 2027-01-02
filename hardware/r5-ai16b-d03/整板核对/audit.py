"""Read the D01 zip directly. Write the independent cross-check into an empty directory. Python 3.10+ and openpyxl."""
import json,math,csv,hashlib,io,sys,zipfile
from collections import defaultdict,Counter
from pathlib import Path
import openpyxl
if not __debug__:raise RuntimeError("assertions required")
Z=zipfile.ZipFile(sys.argv[1]);dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
files=set(Z.namelist())
def write(k,t):
 with (dest/(k+'.csv')).open('x',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(t)
def only(s):
 a,=[n for n in files if n.endswith(s)];return a
def table(t):return list(csv.reader(io.StringIO(Z.read(only(t)).decode('utf-8-sig'))))[1:]
def js(t):return json.loads(Z.read(only(t)))
def parse(name):
 pages={}
 for raw in Z.read(name).decode('utf-8-sig').splitlines():
  if not raw:continue
  a,b=raw.split('||',1);head=json.loads(a);kind=head['type'];key=(kind,head.get('id'));b=b.removesuffix('|')
  value=json.loads(b)if b else None
  if kind=='DOCHEAD':
   live={};pages[value['uuid']]=live
  if value is not None:live[key]=value
  else:live.pop(key,None)
 return pages,live
def attrs(records):
 a=defaultdict(dict)
 for (k,i),x in records.items():
  if k=='ATTR':a[x['parentId']][x['key']]=x['value']
 return a
h={p:dig for dig,p in (s.split('  ',1)for s in Z.read('SHA256SUMS').decode().splitlines())}
assert not Z.testzip() and set(h)==files-{'SHA256SUMS'} and len(files)==250==len(Z.namelist())
for name,v in h.items():assert hashlib.sha256(Z.read(name)).hexdigest()==v,name
wb=openpyxl.load_workbook(io.BytesIO(Z.read('AI16B_双板逐件核对.xlsx')),read_only=True,data_only=True)
def wbrows(name):return list(wb[name].values)[1:]
a=wbrows('逐件核对');b=wbrows('禁贴及焊盘');assert len(a)==212 and len(b)==36
bom={(r[0],r[1]):r for r in a};dnp={(r[0],r[1]):r for r in b}
assert len(bom)==212 and len(dnp)==36 and not bom.keys()&dnp.keys()
grp=wbrows('按型号汇总');assert len(grp)==len(set(r[10] for r in a))==94
for g in grp:
 q=[r for r in a if r[10]==g[0]]
 assert [sum(r[5] for r in q if r[0]==k)for k in ['主板','Link51']]==list(g[4:6]) and sum(r[5]for r in q)==g[6],g[:7]
 assert all(r[2]==g[1]and r[4]==g[3] for r in q)
items=[['板','位号','原理页','层号','原生角度','原点Xmm','原点Ymm','编号盘','定位盘','计料','型号','编码','Excel料号与计料状态','图纸位号和原生板位姿']]
pads=[['板','位号','脚号','网络','层','原生库落点Xmm','原生库落点Ymm','回执Xmm','回执Ymm','误差mm','原生对象ID']]
routes=[['板','网络','编号盘','独立位号','各层线段数','过孔','原生总线长mm','最小线宽mm','铺铜区域数','说明']]
tally=[]
for nm,board,receipt in [('主板','R5-Main-1229B','pcbExt16B'),('Link51','R5-Link51-1229B','Link51-archive')]:
 refs={}
 for sf in sorted(n for n in files if '/'+board+'/'in n and n.endswith('.esch2')):
  _,sheet=parse(sf)
  for item in attrs(sheet).values():
   if item.get('Designator'):
    k=item['Designator'];refs.setdefault(k,[]).append(Path(sf).stem)
 print('multi-units',[(k,x)for k,x in refs.items()if len(x)>1]);refs={k:'/'.join(sorted(set(x)))for k,x in refs.items()}
 archive=js(receipt+'.json');positions={x[0]:x[1:5]for x in archive['comps']}
 pp,live=parse(only(board+'/pcb/PCB1.epcb2'));ar=attrs(live)
 cnt=Counter(k for k,i in live)
 ns=[k for k in ar if ar[k].get('Designator')]
 assert len(ns)==len(positions)==len(refs)==cnt['COMPONENT']
 assert set(positions)==set(refs)=={ar[k]['Designator']for k in ns}
 refpads=defaultdict(list);pads0=defaultdict(list)
 for r,num,net,x,y in archive['pads']:refpads[r,str(num),net].append((x,y))
 for (k,i),x in live.items():
  if k=='PAD_NET':
   typ,ident,num,pid=json.loads(i);assert typ==k
   pads0[ident].append((pid,num,x['padNet']))
 if nm=='主板':
  devs={v['props']['Designator']:v for v in js('schExt16B.json')['net']['components'].values()}
  spec={k:(x['props'].get('Manufacturer Part'),x['props'].get('Supplier Part'),x['props']['Add into BOM'])for k,x in devs.items()}
 else:spec={r[0]:(r[1],r[3],r[5])for r in table('link_revX_原生物料含非采买.csv')}
 dxs=[];bynet=defaultdict(list)
 for cid in ns:
  r=ar[cid]['Designator'];s=live['COMPONENT',cid]
  x,y,ang,z=[s[k]for k in ('x','y','angle','layerId')]
  assert all(abs(m-n)<.0002 for m,n in zip((x,y,z),(positions[r][0],positions[r][1],positions[r][3]))),(r,x,y,ang,z,positions[r])
  assert abs((ang-positions[r][2]+180)%360-180)<.001
  lib=pp[ar[cid]['Footprint']];lp={i:t for(k,i),t in lib.items()if k=='PAD'}
  assert set(lp)=={t[0] for t in pads0[cid]},(r,len(lp),len(pads0[cid]))
  for pid,num,net in pads0[cid]:
   pad=lp[pid];assert pad['num']==num,(r,pid,num)
   if num and nm=='主板':assert devs[r]['pinInfoMap'][num]['net']==net,(r,num,net)
   if num:bynet[net].append((r,num))
   theta=math.radians(ang);u=pad['centerX'];v=pad['centerY']*(1 if z==1 else -1)
   p=x+u*math.cos(theta)-v*math.sin(theta);q=y+u*math.sin(theta)+v*math.cos(theta)
   rr=refpads[r,num,net];dist=lambda a:math.hypot(a[0]-p,a[1]-q)
   best=min(rr,key=dist);rr.remove(best);e=dist(best)*.0254
   dxs.append((e,r,num,p,q,best))
   pads.append([nm,r,num,net,z,*[round(l*.0254,7)for l in [p,q,*best]],round(e,8),pid])
  model,code,add=spec[r];add=add=='yes'
  assert (nm,r)in (bom if add else dnp),(nm,r)
  if add:
   line=bom[nm,r]
   assert line[2]==model and line[4]==(code or '原生未填'),(r,model,code,line[:5])
   assert line[11]==('顶面' if z==1 else '底面') and abs((line[14]-ang+180)%360-180)<.001 and max(abs(line[12]-x*.0254),abs(line[13]-y*.0254))<.006,(r,line[11:15],x,y,ang)
  numbered=sum(bool(v[1])for v in pads0[cid])
  items.append([nm,r,refs[r],z,round(ang,4),round(x*.0254,6),round(y*.0254,6),numbered,len(lp)-numbered,int(add),model,code,'一致'if add else '不计料表存在','一致'])
 print(nm,'max center deviation',sorted(dxs,reverse=True)[:3])
 assert max(t[0]for t in dxs)<.002 and not any(refpads.values())
 nets={json.loads(i)[1]for k,i in live if k=='NET'};assert nets==set(bynet)
 for net in sorted(nets):
  matches=[(k,obj) for (k,i),obj in live.items()if obj.get('netName')==net]
  wires=[o for k,o in matches if k=='LINE'];vias=sum(k=='VIA'for k,o in matches)
  length=math.fsum(math.hypot(a['endX']-a['startX'],a['endY']-a['startY'])for a in wires)*.0254
  routes.append([nm,net,len(bynet[net]),len({i[0]for i in bynet[net]}),dict(sorted(Counter(r['layerId']for r in wires).items())),vias,round(length,6),round(min((r['width']for r in wires),default=0)*.0254,6),sum(k=='POUR'for k,o in matches),'按原生线段中心累计，不含铜区等效路径' if net else '空网分列，不能视为同一功能网'])
 tally.append([nm,len(refs),len(dxs),cnt['LINE'],cnt['VIA'],cnt['POUR'],cnt['POURED'],cnt['RULE'],len(nets)-1])
 print(tally[-1])
assert len(items)==249 and len(pads)==815
write('01_两板248件源文件与BOM',items);write('02_两板814盘坐标和网名',pads);write('03_两板原生网络统计',routes)
write('04_原生对象清点',[['板','位号','焊盘','走线','过孔','铺铜区','已铺铜对象','规则','有名网']]+tally)
