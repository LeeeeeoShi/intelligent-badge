"""Generate provisional design quantities directly from KiCad XML, no price lookups."""
from pathlib import Path
import xml.etree.ElementTree as X
import csv,collections,re,hashlib
p=Path(__file__).resolve().parent
def read(n):
 with (p/n).open(encoding="utf-8-sig") as f:return list(csv.reader(f))[1:]
def write(n,head,rows):
 with (p/n).open('w',encoding="utf-8-sig",newline='') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
net=X.parse(p/'net.xml')
positions={l[0]:l for l in read('placement.csv')}
cmp={l[0]:l for l in read('bom_crosscheck.csv')}
dnp={c.get('ref') for c in net.iter('comp')if c.find("property[@name='dnp']") is not None}
assert dnp=={'JP1','JP2'}
qty=collections.defaultdict(list)
rows=[]
pads={'J4','J8','TP1','TP2','TP3'}
for c in net.iter('comp'):
 ref=c.get('ref')
 f={a.get('name'):a.text or '' for a in c.findall('fields/field')}
 val=c.findtext('value');fp=c.findtext('footprint') or ''
 mpn=f['MPN'];code=f.get('LCSC','')
 assert [val,fp,mpn,code]==cmp[ref][1:5],ref
 pos=positions.get(ref)
 if ref=='NFC1':
  assert pos is None and c.find("property[@name='exclude_from_board']") is not None
  side='机内贴装'
 else:
  assert pos and pos[6]==fp.split(':')[-1],ref
  side=pos[2].split('.')[0]
 kind='主板'
 note='供货与价格待核'
 if ref in pads:kind='PCB 自带';note='无需单购'
 elif ref=='NFC1':kind='图外件';note='标签含天线，供应商、尺寸与磁环共存待核'
 elif ref=='J2':note='磁吸连接器图纸、针序、供货待核'
 elif ref in dnp:kind='维修选装';note='默认不装，无钢网开口。维修需同时短接 JP1 和 JP2，操作前断电，维修后恢复开路'
 elif cmp[ref][7]:note=cmp[ref][8]
 elif ref=='ENC1':note='原厂脚位，定位槽为试配替代，须实物和板厂复核'
 units=int(ref not in pads and ref not in dnp)
 link=cmp[ref][9] if 'item.szlcsc.com' in cmp[ref][9] else ''
 rows.append([ref,side,kind,val,fp,mpn,code,units,5*units,20*units,note,link])
 if units:qty[kind,mpn,code,fp,link].append((ref,val,note))
assert set(cmp)=={r[0] for r in rows}==set(positions)-{'H1','H2'}|{'NFC1'}
assert sum(map(len,qty.values()))==len(rows)-len(pads)-len(dnp)
write('BOM_位号_待审.csv','位号 面 类型 网表值 封装 MPN 立创编号 单台 5台 20台 核查事项 料号入口未核价'.split(),rows)
out=[]
for (kind,mpn,code,fp,link),parts in qty.items():
 note=" / ".join(sorted({i[2]for i in parts}))
 units=len(parts)
 out.append([kind,mpn,code,fp,' / '.join(sorted({i[1]for i in parts})),','.join(i[0] for i in parts),units,5*units,20*units,note,link])
write('BOM_合并_待审.csv','类型 MPN 立创编号 封装 网表值 位号 单台 5台 20台 核查事项 料号入口未核价'.split(),out)
print('网表位号',len(rows),'板载采购位号',len(rows)-len(pads)-len(dnp)-1,'图外 NFC 1','裸焊盘',len(pads),'分组',len(out))
print('同料号异型号或封装',[(k,v)for k,v in ((k,{(row[5],row[4]) for row in rows if row[6]==k}) for k in set(r[6] for r in rows) if k)if len(v)>1])
