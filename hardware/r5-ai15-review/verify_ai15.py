"""Read-only check of an extracted AI15 D01 review bundle. Python 3.9+, standard library."""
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
    main = read_manifest(root / '22_工程快照/R5-13_AI15.sha256', native / 'revAI15')
    link = rows('19_最终验收/AI15_Link51保护核验.csv')
    protected = {native / 'R5-Link51-1229B' / k: value for k, value in link}
    require(len(main) == 23 and len(protected) == 7 and main | set(protected) <= manifest, '原生清单')
    for f, expected in protected.items():
        require(digest(f) == expected, str(f))
    print('SHA256 OK', len(manifest), '项。主板 23 文件，Link51 7 文件')
    r = receipt('repourAI15h')
    require(r['ss'] == [['P' + str(i), True] for i in range(1, 19)] and r['saved']
            and r['preStrict'] and r['strict'] and r['rebuilt'] == 2
            and clean(r['before']) and clean(r['detail']), '保存与重铺记录')
    require(receipt('layerExt15') == [[1, 2, 15, 16], [['GND', 15], ['GND', 16]]], '层与铺铜')
    prior = None
    for suffix in ('AI15', 'Ext15'):
        s, p = receipt('sch' + suffix), receipt('pcb' + suffix)
        require(s['id'] == p['id'] and s['ready']['ok'] and s['pass'] and not s['drc']
                and [a[0] for a in s['pages']] == [a[0] for a in r['ss']], suffix + ' ERC')
        require(p['pass'] and clean(p['detail']) and p['counts'] == [225, 3632, 458, 2]
                and not p['rats'] and p['pages'] and not p['pages'][-1]['hasMore']
                and all(a['total'] == 0 and not a['items'] for a in p['pages']), suffix + ' DRC/飞线')
        dev = {v['props']['Designator']: v for v in s['net']['components'].values()}
        pins = {(d, k): v['net'] for d, c in dev.items() for k, v in c['pinInfoMap'].items()}
        pads = [(d, k, n) for d, k, n, *_ in p['pads'] if k]
        require(len(dev) == len(p['comps']) == 225 and len(pins) == 730 and len(pads) == 745
                and len(p['pads']) == 747 and set(pins) == {(d, k) for d, k, n in pads}
                and all(pins[d, k] == n for d, k, n in pads), suffix + ' 图板逐脚')
        require(dev['R91']['props']['Populate'] == 'DNP' and dev['R91']['props']['Add into BOM'] == 'no'
                and sum(v['props']['Add into BOM'] == 'yes' for v in dev.values()) == 195, 'R91/BOM')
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
    print('两处重铺、18 页保存、本机和外盘复开回执一致，730 键与 745 编号盘相符')
    fmt = [receipt('AI15valid' + Path(r[0]).stem)['summary'] for r in rows('13_电气检查/AI15_文件格式.csv')]
    require(len(fmt) == 20 and [sum(x[k] for x in fmt) for k in ('error','warning','info')] == [0,0,19], '格式检查')
    by_net, by_component = defaultdict(set), defaultdict(list)
    copper = rows('13_电气检查/AI15_逐盘与实铜.csv')
    require(Counter((r[0],r[1]) for r in copper) == Counter((d+'.'+k,n or '_') for d,k,n in pads), '铜表与盘表')
    for pad, net, *_, component in copper:
        by_component[component].append(net)
        if net != '_':
            by_net[net].add(component)
    require(len(by_net) == 126 and all(len(c) == 1 for c in by_net.values()), '网络分裂')
    require(all(len(set(v)) == 1 and ('_' not in v or len(v) == 1) for v in by_component.values()), '混网或空网共铜')
    old = rows('21_问题与整改/AI15_97条回归.csv')
    require(len(old) == 97 and {int(r[0]) for r in old} == set(range(1,98))
            and all(r[1] in by_net and r[11] == '0' and r[-1] == r[1] for r in old), '97 项回归')
    l = receipt('Link51-archive')
    require(len(l['comps']) == 18 and len(l['pads']) == 57 and not l['rat']['total'] and clean(l['drc']), 'Link51 归档')
    print('逐文件格式结果 0 错误、0 警告、19 信息。铜表 126 网，历史 97 项。Link51 归档 57 盘')

    def table(prefix, title):
        found = list(root.glob(prefix + '_*/AI15_' + title + '.csv'))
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
    q=subset('启动电荷守恒',lambda t:t[0]=='AI15' and t[3]=='0.1' and t[6:8]==['25','0'])
    require(len(q)==81 and abs(max(float(t[10])for t in q)-97.58136)<.001,'0.1ms')
    negative=subset('启动外推与并发界限',lambda t:t[:4]==['0.1','1.265','25','0'])
    require(len(negative)==1 and float(negative[0][7])>108,'强压力反例')
    q=subset('挂起附加负载边界',lambda t:t[:2]==['双源或误开','短路'] and t[5]=='0')
    require(len(q)==1 and 44<float(q[0][7])<45,'挂起')
    ret=table('14','相较AI14回流')
    require(len(ret)==606 and all(t[-1]=='持平'for t in ret),'回流')
    require(len(table('03','原生分组对照'))==92 and len(table('17','全件BOM与坐标'))==225, '装配')
    paste=table('16','锡膏面积比')
    require(len(paste)==698 and not any(t[2].startswith('R91.')for t in paste),'禁贴')
    require(len(table('16','十处丝印复验'))==10 and not table('16','固定轮廓压窗'),'丝印')
    require(len(table('16','飞针对照'))==755 and len(table('16','孔坐标'))==469,'孔图及飞针')
    print('电源模型与保留反例、物料和制造层检查记录相符')
    idx=rows('02_需求与历史资料/AI15_逐行/核对表索引.csv')
    require(len(idx)==14 and sum(int(x[1])for x in idx)==4137, '十四表')
    full={r[0]:r for r in table('19','824项逐条复核')}
    require(len(full)==824 and len(table('19','独立项复核索引'))==1005, '独立项')
    for r in full.values():dig(r[7],r[9])
    pair=table('19','691项逐行证据定位')
    require(len({r[0] for r in pair})==len(pair)==691 and sum(r[3]=='限定项核符'for r in pair)==4, '本轮范围')
    require(len(table('19','141项风险处置'))==141 and len(table('19','550项补证复查'))==550, '分组')
    for r in pair:
        require(r[7]!=r[10] and r[4]==full[r[0]][10] and r[3]==full[r[0]][4] and not r[15], r[0])
        for j in (7,10):dig(r[j],r[j+1])
    require(len(table('19','30项阶段检查'))==len(rows('review.csv'))==30, '反馈入口')
    require(len(table('20','33项试验卡'))==33 and len(table('21','历史15项'))==15, '验收范围')
    print('691 项双证据文件与版本摘要匹配。仅核既有记录，未运行 EDA。实物 0/33，HOLD。')
if __name__ == '__main__':
    try:
        check((Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent).resolve())
    except (OSError, ValueError, KeyError, TypeError, IndexError, csv.Error) as error:
        sys.exit('核验中止，请保留原件并核对解压目录、版本与差异文件。' + str(error))
