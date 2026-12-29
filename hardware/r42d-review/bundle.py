from production import *
import zipfile
D=P('坐标采购')
table=rows(D/'合并采购明细.csv')
save(D/'受控版本索引.csv','工程 版本 位号 型号 采购料号 状态 原表说明 SHA256',[[r['工程'],'R4.2 RH / D' if r['工程']=='Pro21_c50' else 'R2 RH',r['位号'],r['型号'],r['料号'],'仅作核料'if r['料号'] else '缺供应渠道编号，按型号待确版',r['说明'],r['SHA256']]for r in table])
for n,quantity in [('Link51',13),('Pro21_c50',166)]:
 assert len(rows(D/n/'贴装.csv'))==quantity
 assert len(rows(D/n/'位号索引.csv'))==len(get(n)['fp'])
 assert len(rows(D/n/'孔与膏窗.csv'))==len(get(n)['holes'])
 assert all(r['一致']=='True'for r in rows('审查/板库实层.csv'))
 for row in rows(D/n/'贴装.csv'):
  x,y=map(float,[row['POS_X'],row['POS_Y']]);side,X,Y,ang,*_=get(n)['fp'][row['位号']]
  assert abs(x-X)<.000001 and abs(y+Y)<.000001 and side==row['面'] and abs(math.remainder(ang-float(row['旋转deg']),360))<.0001
(D/'先读_HOLD.md').write_text('''# REVIEW ONLY · 禁止投板、开钢网、下单、烧录、外发

同一套按主板 R4.2 RH / D 一片、Link51 R2 RH 一片核算。固定哈希在受控版本索引中。原表说明有八条 R4.1 历史备注，以工程标题、位号和 SHA256 为准。
贴装按 KiCad 10.0.8 双面原生 CSV，毫米，坐标为封装锚点，POS_X = KiCad_X，POS_Y = −KiCad_Y。正反面都按板正视基准。未镜像、未转成贴片机吸取中心和料带零角。机贴主板正面122、背面44，Link51正面13，J2母座通孔另装，配两条0.38绝缘垫条。相同位号跨板独立。
合并采购明细是位号级底表，按料汇总是其分组，不可相加。20套只做线性换算，无损耗、起订量或价格。J2、R206、D7、ENC1、SD1无渠道料号，禁止自动代料。SD1 为 Amphenol 标准件 GTFH08131YHR，按原厂料号核后缀、包装、供货与贴装方向，不使用加高结构。外配核对表不重复计入板料。
钢网逐窗为测量记录，J1四对同位闪绘须去重，净桥以唯一窗为准。孔与膏窗为量测，不含生产底片。TP装前测依据D版电池限界投影，换壳后重算。所有表仅供核图。接口表中的J9/J10同号对应Link51，J2需另核对配合方向。
''')
f=P('坐标采购_REVIEW_ONLY.zip')
items={str(p):p for p in D.rglob('*')if p.is_file() and p.suffix in ['.md','.csv']}
for p in [P('追溯/工程指纹.csv'),P('审查/Pro21_c50/治具净空.csv'),P('审查/Link51/治具净空.csv'),P('结构/SD1接口.csv'),P('结构/SD1端子复验.csv'),P('审查/J5逐针.csv'),P('审查/板库实层.csv'),P('审查/阻容轴向.csv'),*P('审查').glob('*/唯一窗.csv')]:items[str(p)]=p
with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
 for k,p in items.items():z.writestr(zipfile.ZipInfo(k,(2026,12,29,6,40,0)),p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
 z.writestr(zipfile.ZipInfo('清单.sha256',(2026,12,29,6,40,0)),''.join(sha(p)+'  '+k+'\n'for k,p in items.items()))
with zipfile.ZipFile(f) as z:
 assert not z.testzip()
 for k,p in items.items():assert z.read(k)==p.read_bytes()
print(len(items),sha(f))
