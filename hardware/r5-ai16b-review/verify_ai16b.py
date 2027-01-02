"""Read-only check of an extracted AI16B D01 review bundle. Python 3.9+, standard library."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def read_manifest(path, root):
    found = set()
    for line in path.read_text(encoding='utf-8').splitlines():
        value, name = line.split('  ', 1)
        target = (root / name).resolve()
        require(root.resolve() in target.parents and target not in found, name)
        require(digest(target) == value, 'SHA256 ' + name)
        found.add(target)
    return found


def check(root):
    def rows(name):
        with (root / name).open(encoding='utf-8-sig', newline='') as f:
            return list(csv.reader(f))[1:]

    def receipt(key):
        return json.loads((root / 'checks' / (key + '.json')).read_bytes())

    def clean(detail):
        return (detail['state'] == 'passed' and detail['violations'] == []
                and detail['failedItems'] == detail['totalCount'] == 0)

    manifest = read_manifest(root / 'SHA256SUMS', root)
    native = root / '09_嘉立创原生工程'
    main = read_manifest(root / '22_工程快照/R5-13_AI16B.sha256', native / 'revAI16B')
    link = rows('19_最终验收/AI16B_Link51保护核验.csv')
    protected = {native / 'R5-Link51-1229B' / k: value for k, value in link}
    require(len(main) == 23 and len(protected) == 7 and main | set(protected) <= manifest, '原生清单')
    for f, expected in protected.items():
        require(digest(f) == expected, str(f))
    print('SHA256 OK', len(manifest), '项。主板 23 文件，Link51 7 文件')
    r = receipt('repourAI16Bh')
    require(r['ss'] == [['P' + str(i), True] for i in range(1, 19)] and r['saved']
            and r['preStrict'] and r['strict'] and r['rebuilt'] == 2
            and clean(r['before']) and clean(r['detail']), '保存与重铺记录')
    require(receipt('layerExt16B') == [[1, 2, 15, 16], [['GND', 15], ['GND', 16]]], '层与铺铜')
    prior = None
    for suffix in ('AI16B', 'S2', 'Ext16B'):
        s, p = receipt('sch' + suffix), receipt('pcb' + suffix)
        require(s['id'] == p['id'] and s['ready']['ok'] and s['pass'] and not s['drc']
                and [a[0] for a in s['pages']] == [a[0] for a in r['ss']], suffix + ' ERC')
        require(p['pass'] and clean(p['detail']) and p['counts'] == [230, 3652, 458, 2]
                and not p['rats'] and p['pages'] and not p['pages'][-1]['hasMore']
                and all(a['total'] == 0 and not a['items'] for a in p['pages']), suffix + ' DRC/飞线')
        dev = {v['props']['Designator']: v for v in s['net']['components'].values()}
        pins = {(d, k): v['net'] for d, c in dev.items() for k, v in c['pinInfoMap'].items()}
        pads = [(d, k, n) for d, k, n, *_ in p['pads'] if k]
        require(len(dev) == len(p['comps']) == 230 and len(pins) == 740 and len(pads) == 755
                and len(p['pads']) == 757 and set(pins) == {(d, k) for d, k, n in pads}
                and all(pins[d, k] == n for d, k, n in pads), suffix + ' 图板逐脚')
        require(dev['R91']['props']['Populate'] == 'DNP' and dev['R91']['props']['Add into BOM'] == 'no'
                and sum(v['props']['Add into BOM'] == 'yes' for v in dev.values()) == 199, 'R91/BOM')
        targets = {'R15': ('C705784', '56.2kΩ'), 'R85': ('C861231', '220kΩ'), 'R87': ('C705784', '56.2kΩ'), 'R88': ('C861415', '45.3kΩ'), 'R115': ('C852472', '100kΩ'), 'R116': ('C852656', '23.7kΩ'), 'R117': ('C852845', '56kΩ'), 'R123': ('C728561', '47kΩ'), 'R124': ('C326601', '22kΩ'), 'R125': ('C705064', '11kΩ'), 'C6': ('C98195', '4.7uF'), 'C211': ('C15195', '10nF'), 'C102': ('C100042', '10nF'), 'C105': ('C116352', '1uF'), 'C56': ('C3864106', '9.1nF')}
        for ref, spec in targets.items():
            require(tuple(dev[ref]['props'][k] for k in ('Supplier Part','Value'))==spec,ref)
        require(dev['Q11']['props']['Manufacturer Part']=='2N7002WT1G' and
                dev['Q11']['props']['Supplier Part']=='C232391','Q11')
        critical = {'R15':{1:'CE_CTRL',2:'CHG_IN'},'R85':{1:'CE_CTRL',2:'GND'},'C105':{1:'BRIDGE_3V3',2:'GND'},'U24': {1:'CC_DUAL',2:'CC_DUAL',8:'DOCK_SENSE',9:'USB_PROOF',14:'DOCK_OK_N'},
                    'U34': {1:'CC1',2:'CC2',3:'GND',4:'TC_VBUS_DET',5:'',7:'TYPEC_OK_N',11:'GND',12:'BRIDGE_3V3'},
                    'U35': {1:'TYPEC_OK_N',3:'BRIDGE_3V3',4:'CC_ACCEPT',6:'CC_DUAL'},
                    'Q9': {1:'BRIDGE_OK',2:'USB_HOLD',3:'EN1'},'U4': {5:'EN2',6:'EN1'},
                    'R87': {1:'USB_FUSED',2:'BRIDGE_DETECT'}, 'R88': {1:'BRIDGE_DETECT',2:'GND'}, 'R91': {1:'CONFIG_N',2:'USB_HOLD'},'R116': {1:'DOCK_SENSE',2:'GND'},
                    'U5': {3:'GND',8:'GND'}, 'C222': {2:'GND'}}
        critical.update({'R123':{1:'USB_FUSED',2:'USB_PROOF'}, 'R124':{1:'USB_PROOF',2:'GND'},
                         'R125':{1:'USB_FUSED',2:'USB_BLEED'}, 'Q11':{1:'DOCK_REV',2:'GND',3:'USB_BLEED'},
                         'D10':{1:'BRIDGE_DETECT',2:'GND'}, 'Q6':{1:'BRIDGE_DETECT'}})
        for net, actual in [('USB_PROOF',{'U24.9','R123.2','R124.1'}),
                            ('BRIDGE_DETECT',{'D10.1','R87.2','R88.1','Q6.1'}),
                            ('CONFIG_N',{'R91.1','U24.13'})]:
            require({d+'.'+k for (d,k),v in pins.items() if v==net}==actual,net)
        for ref, mp in critical.items():
            for idx, net in mp.items():
                require(pins[ref, str(idx)] == net, ref + '.' + str(idx))
        properties = {key:tuple(val['props'].get(k) for k in ('Value','Device','Footprint','Supplier Part','Manufacturer Part','Add into BOM','Populate')) for key,val in dev.items()}
        state = (properties, pins, sorted(p['pads']), sorted(p['comps']))
        require(prior is None or prior == state, '两次复开不一致')
        prior = state
    print('两处重铺、18 页保存、本机和外盘复开回执一致，740 键与 755 编号盘相符')
    fmt = [receipt('AI16Bvalid' + Path(r[0]).stem)['summary'] for r in rows('13_电气检查/AI16B_文件格式.csv')]
    require(len(fmt) == 20 and [sum(x[k] for x in fmt) for k in ('error','warning','info')] == [0,0,19], '格式检查')
    by_net, by_component = defaultdict(set), defaultdict(list)
    copper = rows('13_电气检查/AI16B_逐盘与实铜.csv')
    require(Counter((r[0],r[1]) for r in copper) == Counter((d+'.'+k,n or '_') for d,k,n in pads), '铜表与盘表')
    for pad, net, *_, component in copper:
        by_component[component].append(net)
        if net != '_':
            by_net[net].add(component)
    require(len(by_net) == 126 and all(len(c) == 1 for c in by_net.values()), '网络分裂')
    require(all(len(set(v)) == 1 and ('_' not in v or len(v) == 1) for v in by_component.values()), '混网或空网共铜')
    old = rows('21_问题与整改/AI16B_97条回归.csv')
    require(len(old) == 97 and {int(r[0]) for r in old} == set(range(1,98))
            and all(r[1] in by_net and r[11] == '0' and r[-1] == r[1] for r in old), '97 项回归')
    l = receipt('Link51-archive')
    require(len(l['comps']) == 18 and len(l['pads']) == 57 and not l['rat']['total'] and clean(l['drc']), 'Link51 归档')
    print('逐文件格式结果 0 错误、0 警告、19 信息。铜表 126 网，历史 97 项。Link51 归档 57 盘')

    def table(prefix, title):
        found = list(root.glob(prefix + '_*/AI16B_' + title + '.csv'))
        require(len(found)==1, title)
        return rows(found[0])
    def subset(title, fn):
        return [x for x in table('06',title) if fn(x)]
    def dig(path, value):
        require((root/path).resolve() in manifest, path)
        require(digest(root/path)==value,path)
    require(len(table('13','跨文件引用回查'))==20, '跨文档索引')
    require(Counter(r[-1] for r in table('06','双源静态792'))=={'11':616,'10':112,'掉电':64}, '双源稳态')
    weak=subset('弱底座与内下拉开路',lambda t:t[:3]==['250','开路','4'])
    require(len(weak)==1 and weak[0][3:5]==['576','0'] and 31.54<float(weak[0][5])<31.55, '弱底座')
    damage=subset('D10短路含源阻与脚漏',lambda t:float(t[0])>=3.6 and float(t[2])<=.6 and float(t[3])<=100 and t[4]=='短路' and float(t[5])<=1)
    require(sum(int(t[6])for t in damage)==4320 and min(float(t[8])for t in damage)>42 and not sum(int(t[10])for t in damage),'D10')
    q=subset('启动电荷守恒',lambda t:t[0]=='AI16B' and t[3]=='0.1' and t[6:8]==['25','0'])
    require(len(q)==81 and abs(max(float(t[10])for t in q)-97.58136)<.001,'0.1ms')
    negative=subset('启动外推与并发界限',lambda t:t[:4]==['0.1','1.265','25','0'])
    require(len(negative)==1 and float(negative[0][7])>108,'强压力反例')
    q=subset('挂起附加负载边界',lambda t:t[:2]==['双源或误开','短路'] and t[5]=='0')
    require(len(q)==1 and 44<float(q[0][7])<45,'挂起')
    ret=table('14','相较AI15回流')
    require(len(ret)==606 and all(t[-1]=='持平'for t in ret),'回流')
    require(len(table('03','原生分组对照'))==91 and len(table('17','全件BOM与坐标'))==230, '装配')
    paste=table('16','锡膏面积比')
    require(len(paste)==703 and not any(t[2].startswith(('R91.','J3.'))for t in paste),'禁贴')
    require(len(table('16','十处丝印复验'))==10 and not table('16','固定轮廓压窗'),'丝印')
    require(len(table('16','飞针对照'))==765 and len(table('16','孔坐标'))==469,'孔图及飞针')
    print('电源模型与保留反例、物料和制造层检查记录相符')

    require(dev['J3']['props']['Populate']=='DNP' and dev['J3']['props']['Add into BOM']=='no','J3')
    for k,w in enumerate(['LCD_IO0','LCD_IO1','LCD_IO2','LCD_IO3','LCD_SCK'],126):
        ref='R'+str(k)
        require(dev[ref]['props']['Supplier Part']=='C728561' and pins[ref,'1']==w and pins[ref,'2']=='GND',ref)
    require(dev['R99']['props']['Supplier Part']=='C25819' and dev['R206']['props']['Value']=='0Ω','R99 R206')
    require(len(rows('专项复核/清单/AI15_第一本1340行核查轨迹.csv'))==1340,'第一本')
    require(len(rows('专项复核/清单/AI16B_补充检查单623行增量复核.csv'))==623,'第二本')
    require(len(table('19','30项阶段检查'))==30 and len(table('20','33项试验卡'))==33,'任务')
    require(len(table('19','独立项复核索引'))==1005 and len(table('21','历史15项'))==15,'逐项复核')
    require(len(table('17','装配属性与禁贴核验'))==230,'装配')
    trace={r[0]:r[1] for r in rows('专项复核/清单/AI15_第一本1340行核查轨迹.csv')}
    import functools
    @functools.lru_cache(None)
    def fingerprint(k):
        require((root/k).resolve() in manifest, k)
        return digest(root/k)
    def group(key,ct):
        results=table('19',key)
        require(len(results)==len({r[0] for r in results})==ct,key)
        return {r[0]:r for r in results}
    allrows=group('独立项复核索引',1005)
    primary=group('824项逐条复核',824)
    other=group('181项另列复核',181)
    pairs=group('691项逐行证据定位',691)
    risk=group('141项风险处置',141)
    pending=group('550项补证复查',550)
    require(primary.keys()|other.keys()==allrows.keys() and pairs.keys()<primary.keys()
            and risk.keys()|pending.keys()==pairs.keys(),'清单范围')
    for grp in (primary,other,pairs,risk,pending):
        require(all(allrows[k]==v for k,v in grp.items()),'分表不同步')
    for i,r in allrows.items():
        require(trace[i]==r[6] and fingerprint(r[12])==r[13],i)
        if i in pairs:
            require(bool(r[15]) and r[12]!=r[15] and fingerprint(r[15])==r[16],i)
    book2={r[0]:r for r in rows('专项复核/清单/AI16B_补充检查单623行增量复核.csv')}
    more=group('补充清单136项二次追查',136)
    require({i for i,r in book2.items() if '旧证' in r[5]}==more.keys(),'补充追查')
    for i,r in more.items():
        require(r[1]==book2[i][1] and fingerprint(r[5])==r[6],i)
    for i,r in book2.items():
        if r[6]:
            require(fingerprint('专项复核/清单/'+r[6])==r[7],i)
    require(fingerprint('AI16B_双板逐件核对.xlsx')=='d4a1ec9395228b004782a7ba4f19d0ae89670dc628c34789896a1df854b0b0c3','核对工作簿')
    require(Counter(r[8] for r in table('06','双源分流KCL'))=={'底座':1446,'USB':1176,'共同':348},'分流')
    require(any(r[:6]==['4','100','250','2','144','144'] for r in table('06','双脚逆向漏电联合回灌')),'释放反例')
    for r in table('07','按装配状态核端点'):
        active={x for x in r[7].split() if x.split('.')[0] not in ('J3','R91')}
        require([len(active),len({x.split('.')[0] for x in active})]==list(map(int,r[5:7])),r[0])
    print('全量索引 1005，双证据 691，补充原行 623，二次追查 136，回查摘要相符')
    print('两本清单、双板原生、逐件核对数据已核。HOLD，仅限审图。')

if __name__=='__main__':
    try:
        check((Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent).resolve())
    except (OSError,ValueError,KeyError,TypeError,IndexError,csv.Error) as error:
        sys.exit('核验中止，请核对解压目录、版本与差异文件。'+str(error))
