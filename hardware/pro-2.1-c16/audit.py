from pathlib import Path
import os,sys,xml.etree.ElementTree as E, csv,hashlib,collections,re
os.chdir(Path(__file__).resolve().parent)
import pcbnew as p,math,json,os
b=p.LoadBoard("Pro21_c16.kicad_pcb")
fs={f.GetReference():f for f in b.GetFootprints()}
bb=b.GetBoardEdgesBoundingBox();ox=bb.GetX();oy=bb.GetY()
def xy(v):return round((v.x-ox)/1e6,4),round((v.y-oy)/1e6,4)
def pos(x,y):return p.VECTOR2I(ox+round(x*1e6),oy+round(y*1e6))
def box(f):
 c=f.GetCourtyard(f.GetLayer());return c.BBox() if c.OutlineCount() else f.GetBoundingBox(False,False)
def rect(f):
 q=box(f);return (*xy(q.GetOrigin()),*xy(q.GetEnd()))

from pathlib import Path
import re,xml.etree.ElementTree as E
def validate():
 root=E.parse('net.xml')
 for r in ['U26','U27']:
  pins={int(a.get('pin')):n.get('name') for n in root.findall('./nets/net') for a in n.findall('node') if a.get('ref')==r}
  assert all(pins[k]==pins[16]=='VDD_3V17' for k in [1,2,7,8]),pins
  assert pins[10]==pins[9]=='GND' and pins[15]=='LCD_2V8',pins
  if r=='U27':assert pins[6]=='GND' and pins[11].startswith('unconnected-')
validate()

from PIL import Image,ImageDraw,ImageFont
con=collections.Counter
tree=E.parse('net.xml')
drc=json.load(open('drc.json'));erc=json.load(open('erc.json'))
nets={(i.get('ref'),i.get('pin')):n.get('name').lstrip('/') for n in tree.findall('./nets/net') for i in n.findall('node')}
bad=[]
for key,n in nets.items():
 ref,pin=key
 if ref not in fs:bad.append((ref,pin,n,'no pcb'));continue
 actual=[a.GetNetname() for a in fs[ref].Pads() if a.GetNumber()==pin]
 if not actual or set(actual)!={n}:bad.append((ref,pin,n,actual))
for ref,f in fs.items():
 for d in f.Pads():
  if d.GetNumber() and (ref,d.GetNumber()) not in nets:bad.append((ref,d.GetNumber(),'-',d.GetNetname()))
print('pins',len(nets),'diff',len(bad),bad[:6])
print('pcb',len(fs),b.GetCopperLayerCount(),b.GetDesignSettings().GetBoardThickness(),len(list(b.GetTracks())))
print('erc',sum(len(s['violations'])for s in erc['sheets']),'drc',con(t['type']for t in drc['violations']),len(drc['unconnected_items']),'parity',len(drc['schematic_parity']))
def save(name,head,rows):
 with open(name,'w',encoding='utf-8-sig',newline='') as h:
  z=csv.writer(h);z.writerow(head);z.writerows(rows)
save('pin_differences.csv',['位号','焊盘','原理图网络','PCB网络','复核说明'],[[r,i,n,m,'模组 NC 脚' if r=='U1' else '卡检测触点，需核对卡座图' if r=='SD1' else '待排查']for r,i,n,m in bad])
def pair(t):
 q=t['items'];return [j['description'] for j in q]
def nname(t):
 for s in pair(t):
  m=re.search(r'\[([^\]]+)\]',s)
  if m:return m[1]
 return '?'
unc=con(nname(t)for t in drc['unconnected_items'])
print('open',unc.most_common(10))
save('open_nets.csv',['网络','未连接数量'],unc.most_common())
save('open_pairs.csv',['网络','端点一','端点二'],[[nname(t),*pair(t)]for t in drc['unconnected_items']])
save('drc_ledger.csv',['严重度','项目','对象','详情','局部坐标mm'],[(t['severity'],t['type'],' / '.join(pair(t)),t['description'],str([(round(i['pos']['x']-ox/1e6,3),round(i['pos']['y']-oy/1e6,3)) for i in t['items']])) for t in drc['violations']])
summary=[]
for key in 'GND PORT_DP PORT_DM SERVICE_DP SERVICE_DM SW_L1 SW_L2 FB ILIM TMR ISET CE_MID COLD_REF HOT_REF MOTOR_N INPUT_OR_RAW VSYS VDD_3V17 BAT USB_RAW USB_FUSED DOCK_RAW DOCK_FUSED DOCK_RETURN_RAW DOCK_REV DOCK_G CHG_IN NTC_SENS TEMP_COLD_OK TEMP_HOT_OK CE_CTRL EN2 USB_HOLD ACT_N BRIDGE_3V3 CC1 CC2 VBUS_SENSE LCD_2V8 LCD_SDA0 LCD_SDA1 LCD_SDA2 LCD_SDA3 LCD_CS_2V8 LCD_SCL_2V8 LCD_RST_2V8'.split():
 ts=[t for t in b.GetTracks() if t.GetNetname()==key];seg=[t for t in ts if t.Type()!=p.PCB_VIA_T]
 summary.append([key,unc[key],len(ts)-len(seg),*(round(sum(t.GetLength()/1e6 for t in seg if t.GetLayer()==l),3)for l in (p.F_Cu,p.B_Cu,p.In1_Cu,p.In2_Cu)),','.join(str(u)for u in sorted({round(t.GetWidth()/1e6,3)for t in seg}))])
save('critical_nets.csv',['网络','未连接','过孔','F线段合计mm（含分支）','B线段合计mm（含分支）','In1 mm','In2 mm','线宽mm'],summary)
save('placement.csv',['位号','值','面','X mm','Y mm','角度','封装','含外框图形','备注'],[[r,f.GetValue(),f.GetLayerName(),*xy(f.GetPosition()),f.GetOrientationDegrees(),str(f.GetFPID().GetLibItemName()),bool(f.GetCourtyard(f.GetLayer()).OutlineCount()),'高度未确认']for r,f in sorted(fs.items())])
print('vias',sum(t.Type()==p.PCB_VIA_T for t in b.GetTracks()),'GND islands',[(z.GetLayer(),z.GetFilledPolysList(z.GetLayer()).OutlineCount())for z in b.Zones()])
c={a.get('ref'):a for a in tree.findall('./components/comp')}
source=Path('../../reports/bom_procurement_master_20261219.csv')
if source.exists():
 old={a['Refs']:a for a in csv.DictReader(source.open(encoding='utf-8-sig'))}
 print('bom refs',len(c),len(old),'only-net',set(c)-set(old),'only-BOM',set(old)-set(c),'only-PCB',set(fs)-set(c),'only-sch',set(c)-set(fs))
 rows=[]
 for r,i in sorted(c.items()):
  t=old.get(r,{})
  val=i.findtext('value','');fp=i.findtext('footprint','')
  fields={f.get('name'):f.text or '' for f in i.findall('fields/field')}
  code=fields.get('LCSC','');model=fields.get('MPN','')
  change=' / '.join(k for k,v in [('Value',val),('Footprint',fp),('LCSC',code),('MPN',model)] if v!=t.get(k,''))
  note={'J2':'缺已锁定货源','NFC1':'图外件，缺具体SKU','J8':'板上焊盘','J4':'板上焊盘','R16':'3k 待电池与热确认','ENC1':'封装错误，暂停采购','JP1':'0Ω，装配默认态待确认','JP2':'0Ω，装配默认态待确认'}.get(r,'测试点' if r.startswith('TP')else '未核实时价')
  rows.append([r,val,fp,model,code,t.get('MPN'),t.get('LCSC'),change,note,t.get('URL')])
 save('bom_crosscheck.csv',['位号','网表值','封装','网表MPN','网表LCSC','旧采购MPN','旧采购LCSC','字段不同','处理','历史链接'],rows)
 print('BOM diffs',con(r[7]for r in rows))
poly=p.SHAPE_POLY_SET();assert b.GetBoardPolygonOutlines(poly,False)
outline=poly.COutline(0)
points=[xy(outline.CPoint(i)) for i in range(outline.PointCount())]
def geom(board):
 q=p.SHAPE_POLY_SET();assert board.GetBoardPolygonOutlines(q,False)
 return [[tuple(loop.CPoint(j))for j in range(loop.PointCount())]for loop in [q.COutline(i) for i in range(q.OutlineCount())]]
if Path('../floorplan_review_v6.kicad_pcb').exists():
 prev=p.LoadBoard('../floorplan_review_v6.kicad_pcb')
 assert geom(prev)==geom(b)
 assert set(fs)=={f.GetReference()for f in prev.GetFootprints()}
 for f in prev.GetFootprints():
  r=f.GetReference()
  if r in 'ENC1 J1 H1 H2 SW1 J2'.split():
   assert (f.GetPosition(),f.GetLayer(),f.GetOrientationDegrees())==(fs[r].GetPosition(),fs[r].GetLayer(),fs[r].GetOrientationDegrees()),r
 print('same outline, fixed datums, footprints verified')
def left(y):
 return min(x1+(x2-x1)*(y-y1)/(y2-y1) for (x1,y1),(x2,y2) in zip(points,points[1:]+points[:1]) if min(y1,y2)<=y<max(y1,y2))
for y in [40.5,41,42.125,42.75]:print('left',y,round(left(y),3))
print('f battery check',[(r,rect(f))for r,f in fs.items() if f.GetLayer()==p.F_Cu and r[0]not in 'RC' and rect(f)[0]<37.9 and rect(f)[2]>7.9 and rect(f)[1]<43 and rect(f)[3]>1])
for l in (p.F_Cu,p.B_Cu):
 k=34
 im=Image.new('RGB',(1800,2160),'#eff3f6');dr=ImageDraw.Draw(im)
 def pp(a):return (round(127+a[0]*k),round(163+a[1]*k))
 def font(j):return ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',j)
 dr.text((70,40),'PRO 2.1   /   C16     '+('F  ·  SCREEN SIDE' if l==p.F_Cu else 'B  ·  REAR, FRONT-THROUGH VIEW'),font=font(48),fill='#142b40')
 dr.text((73,105),'PLACEMENT REVIEW     /     1.0 mm     /     4 layers     /     NOT FOR PRODUCTION',font=font(24),fill='#874e36')
 dr.polygon([pp(a)for a in points],fill='#1c3246',outline='#0b1420',width=4)
 for i in range(0,55,5):
  dr.text((87,pp((0,i))[1]),str(i),font=font(18),fill='#294256',anchor='mm')
  if i<46:dr.text((pp((i,0))[0],2028),str(i),font=font(18),fill='#294256',anchor='mm')
 for r,f in fs.items():
  if f.GetLayer()!=l:continue
  x,y,X,Y=rect(f);col='#89513d' if r in 'U5 U4 U12 U3 L1 U14 Q7 Q2 Q4 Q3 Q8 D4'.split()else '#286266' if r[0] in 'JU' else '#344a61'
  dr.rectangle([pp((x,y)),pp((X,Y))],fill=col,outline='#97b1b9',width=2)
 for t in b.GetTracks():
  if not t.IsOnLayer(l):continue
  if t.Type()==p.PCB_VIA_T:
   a,c=pp(xy(t.GetPosition()));dr.ellipse((a-7,c-7,a+7,c+7),outline='white',width=2);continue
  dr.line([pp(xy(t.GetStart())),pp(xy(t.GetEnd()))],fill=('#8aa7a6' if t.GetNetname()=='GND' else '#54edea' if t.GetNetname().endswith(('_DM','_DP'))else '#ffbf55'),width=max(3,round(t.GetWidth()/1e6*k)))
 for r,f in fs.items():
  for d in f.Pads():
   if not d.IsOnLayer(l) and not d.GetDrillSize().x:continue
   q=d.GetBoundingBox();dr.rectangle([pp(xy(q.GetOrigin())),pp(xy(q.GetEnd()))],outline='#f47762' if r=='ENC1' else '#c4ad85',width=2)
  if f.GetLayer()!=l:continue
  x,y,X,Y=rect(f)
  j=max(13,min(33,round(min((X-x)*k/(len(r)*.68),(Y-y)*k*.68))))
  dr.text(pp(((x+X)/2,(y+Y)/2)),r,font=font(j),anchor='mm',fill='white',stroke_fill='#152e43',stroke_width=2)
 for a,c,col in [((7.9,1),(37.9,43),'#aabff5'),((37.995,6),(44.295,24),'#ed6955')]:
  dr.rectangle([pp(a),pp(c)],outline=col,width=4)
 dr.line([pp(a)for a in points+[points[0]]],fill='#62bbaa',width=3)
 dr.text((125,2080),'Blue   battery projection       Red   antenna / ENC risk       Cyan   USB       Copper pours hidden       mm',font=font(25),fill='#1f4056')
 im.save('layout_'+('F' if l==p.F_Cu else 'B')+'.png')
 im.thumbnail((580,700));im.save('/tmp/pro-layout-'+str(l)+'.png')

