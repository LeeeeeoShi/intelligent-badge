"""Read-only check of an extracted AI14 D01 review bundle. Python 3.9+, standard library."""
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
    main = read_manifest(root / '22_工程快照/R5-13_AI14.sha256', native / 'revAI14')
    link = rows('19_最终验收/AI14_Link51保护核验.csv')
    protected = {native / 'R5-Link51-1229B' / k: value for k, value in link}
    require(len(main) == 23 and len(protected) == 7 and main | set(protected) <= manifest, '原生清单')
    for f, expected in protected.items():
        require(digest(f) == expected, str(f))
    print('SHA256 OK', len(manifest), '项。主板 23 文件，Link51 7 文件')
    r = receipt('repourAI14h')
    require(r['ss'] == [['P' + str(i), True] for i in range(1, 19)] and r['saved']
            and r['preStrict'] and r['strict'] and r['rebuilt'] == 2
            and clean(r['before']) and clean(r['detail']), '保存与重铺记录')
    require(receipt('layerExt14') == [[1, 2, 15, 16], [['GND', 15], ['GND', 16]]], '层与铺铜')
    prior = None
    for suffix in ('AI14', 'Ext14'):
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
        targets = {'R15':('C25819','47kΩ'),'R85':('C25808','120kΩ'),'C105':('C116352','1uF'),
                   'R87':('C23080','56.2kΩ'),'R88':('C23058','45.3kΩ'),'R116':('C25873','23.2kΩ'),
                   'R123':('C25792','47kΩ'),'R124':('C25768','22kΩ'),'R125':('C25749','11kΩ'),
                   'C56':('C3864106','9.1nF')}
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
    fmt = [receipt('AI14valid' + Path(r[0]).stem)['summary'] for r in rows('13_电气检查/AI14_文件格式.csv')]
    require(len(fmt) == 20 and [sum(x[k] for x in fmt) for k in ('error','warning','info')] == [0,19,19], '格式检查')
    by_net, by_component = defaultdict(set), defaultdict(list)
    copper = rows('13_电气检查/AI14_逐盘与实铜.csv')
    require(Counter((r[0],r[1]) for r in copper) == Counter((d+'.'+k,n or '_') for d,k,n in pads), '铜表与盘表')
    for pad, net, *_, component in copper:
        by_component[component].append(net)
        if net != '_':
            by_net[net].add(component)
    require(len(by_net) == 126 and all(len(c) == 1 for c in by_net.values()), '网络分裂')
    require(all(len(set(v)) == 1 and ('_' not in v or len(v) == 1) for v in by_component.values()), '混网或空网共铜')
    old = rows('21_问题与整改/AI14_97条回归.csv')
    require(len(old) == 97 and {int(r[0]) for r in old} == set(range(1,98))
            and all(r[1] in by_net and r[11] == '0' and r[-1] == r[1] for r in old), '97 项回归')
    l = receipt('Link51-archive')
    require(len(l['comps']) == 18 and len(l['pads']) == 57 and not l['rat']['total'] and clean(l['drc']), 'Link51 归档')
    print('逐文件格式结果 0 错误、19 警告、19 信息。铜表 126 网，历史 97 项。Link51 归档 57 盘')
    power = rows('06_供电与功耗/AI14_双源静态792.csv')
    require(Counter(r[-1] for r in power) == {'11':616,'10':112,'掉电':64}, '双源模型')
    leak = rows('06_供电与功耗/AI14_残压与回灌.csv')
    require(len(leak)==20736 and max(float(r[-1]) for r in leak)<26.12, '正常回灌窗口')
    weak = rows('06_供电与功耗/AI14_弱底座与内下拉开路.csv')
    require(len(weak)==128 and {r[0]:r[4] for r in weak if r[1:3]==['开路','4'] and r[0] in ('225','250')}=={'225':'0','250':'18'}, '弱源反例')
    damage = rows('06_供电与功耗/AI14_D10短路含源阻与脚漏.csv')
    cases = [r for r in damage if float(r[0])>=4 and float(r[2])<=.6 and float(r[3])<=100 and r[4]=='短路' and float(r[5])<=1]
    require(sum(int(r[6]) for r in cases)==3456 and not sum(int(r[10]) for r in cases)
            and min(float(r[8]) for r in cases)>131.4,'D10有界故障')
    e1 = rows('06_供电与功耗/AI14_泄放支路全温窗口复算.csv')
    require(any(r[1:8]==['10950','11050','原公差','4','100','250','5'] and float(r[9])<59.11
                and 6.9<float(r[11])<7 and r[12]=='True' for r in e1),'选件窗口')
    require(any(r[0]=='原公差' and r[3:8]==['原公差','4','100','250','5']
                and float(r[11])<0 and r[12]=='False' for r in e1),'原始挂起反例')
    gates = rows('03_器件选型与BOM/AI14_E1装配约束_禁止下单.csv')
    require([r[:-2] for r in gates]==rows('03_器件选型与BOM/AI14_原生分组对照.csv')
            and [r[3] for r in gates if r[-2].startswith('强制')]==['R125'],'装配约束')
    holes = rows('16_制造工艺检查/AI14_孔坐标.csv')
    require(Counter(r[0] for r in holes)=={'PTH':464, 'NPTH':5}, '钻孔')
    ann = rows('16_制造工艺检查/AI14_逐孔对阻焊开窗.csv')
    require(Counter(r[0] for r in ann)=={'T':458, 'B':458} and
            all(float(r[8])>=0.165 and float(r[9])>0 and float(r[11])==0 for r in ann), '逐孔阻焊')
    paste = rows('16_制造工艺检查/AI14_锡膏面积比.csv')
    require(len(paste)==700 and all(float(r[-1])==0 for r in paste), '孔膏交叠')
    require(len(rows('16_制造工艺检查/AI14_固定轮廓压窗.csv'))==10, '保留固定轮廓问题')
    stencil=rows('16_制造工艺检查/AI14_R91封窗候选回读.csv')
    require(stencil[0][3:7]==['438','436','437','435'] and float(stencil[0][8])==0,'R91封窗')
    now = rows('14_回流与信号完整性/AI14_相较AI13回流.csv')
    require(len(now)==609 and Counter(r[-1] for r in now)=={'持平':585,'增加':6,'减小':6,'新增':9,'不再走该面':3}
            and {r[0] for r in now if r[-1]=='增加'}=={'DOCK_REV','USB_FUSED'},'回流差')
    vdd = [r for r in now if r[:3]==['VDD_3V17','L4','L3']]
    require(len(vdd)==3 and all(float(r[10])<-.249 for r in vdd) and min(float(r[11]) for r in vdd)<-3.744,'VDD三组恢复')
    trunk=rows('14_回流与信号完整性/AI14_原供电路径复投影.csv')
    require(len(trunk)==12 and max(abs(float(r[9])) for r in trunk)<.001,'主干复投影')
    stages = rows('19_最终验收/AI14_30项阶段检查.csv')
    require(len(stages) == 30 and all((root / r[4]).resolve() in manifest for r in stages), '验收依据')
    require(Counter(r[2] for r in stages) == {'通过':5,'已整改':6,'未解决':9,'待供方确认':5,'待板厂回参':2,'待实物验证':3}, '阶段状态')
    feedback = rows('review.csv')
    require(len(feedback)==30 and all(len(f)==20 and int(f[0])==int(r[0]) and f[2]==r[2] and f[5]==r[4]
                  for f,r in zip(feedback,stages)), '反馈表与30项证据')
    scope = rows('19_最终验收/AI14_824项逐条复核.csv')
    index = rows('19_最终验收/AI14_独立项复核索引.csv')
    answer = {r[0]:r for r in index}
    require(len(index)==len(answer)==1005 and len(scope)==len({r[0] for r in scope})==824, '824个原行号')
    for r in scope:
        require(answer[r[0]][4:6]==[r[4],r[7]] and len(r[10])==64, '索引 ' + r[0])
        file = (root/r[7]).resolve()
        require(file in manifest and digest(file)==r[9] and r[14:]==['','',''], '原条目证据 ' + r[0])
    require(Counter(r[4] for r in scope)=={'部分有据':122,'发现风险':141,'待供方资料':140,'待验证':115,
        '待工艺回参':92,'待人工复核':81,'说明或表头':45,'本版不适用':40,'限定项核符':48},'逐项统计')
    tracked = {}
    for size,title,limited in [(141,'141项风险处置',0),(557,'557项补证复查',7)]:
        group=rows('19_最终验收/AI14_'+title+'.csv')
        require(len(group)==size and sum(r[5]=='限定项核符' for r in group)==limited,title)
        for r in group:
            require(r[0] not in tracked and r[12:]==['','',''] and answer[r[0]][4:6]==[r[5],r[8]], '分表行 '+r[0])
            require(all((root/r[x]).resolve() in manifest for x in (8,10)), '主次证据 '+r[0])
            tracked[r[0]]=r
    require(len(tracked)==698 and all(tracked[r[0]][11]==r[10] for r in scope if r[0] in tracked),'698条来源')
    pair = rows('19_最终验收/AI14_698项逐行证据定位.csv')
    require(len(pair)==698 and set(tracked)=={x[0] for x in pair},'双证据覆盖')
    cache={}
    for r in pair:
        t=tracked[r[0]]
        require(r[7]!=r[10] and [r[7],r[10],r[4],r[2],r[3]]==[t[8],t[10],t[11],t[4],t[5]],r[0])
        for j in (7,10):
            if r[j] not in cache:
                cache[r[j]]=digest(root/r[j])
            require(cache[r[j]]==r[j+1] and r[j+2],r[0])
    print('698 条双证据与来源一致，新增 7 项限定核符，余 691 项有缺口')
    via = rows('14_回流与信号完整性/AI14_逐孔回地变化.csv')
    require(Counter(r[-1] for r in via)=={'持平':297,'取消或改网':4,'新增或改网':2,'缩短':1},'地孔')
    require(receipt('pcbAI14c2')['detail']['totalCount']==5 and clean(receipt('pcbAI14d')['detail']),'整改前后')
    power = rows('06_供电与功耗/AI14_启动电荷守恒.csv')
    require(len(power)==10206 and max(float(r[-1]) for r in power)<1e-6,'电荷误差')
    for version,t,count in [('AI13',.2,0),('AI14',.2,0),('AI14',.1,30)]:
        part=[r for r in power if r[0]==version and float(r[3])==t and r[6:8]==['25','0']]
        require(len(part)==81 and sum(float(r[10])>100 for r in part)==count,'启动窗口 '+version)
    flow = rows('06_供电与功耗/AI14_双源分流KCL.csv')
    require(len(flow)==2970 and max(float(r[9]) for r in flow)<1e-4,'KCL')
    require(len(rows('07_GPIO与接口/AI14_空网逐盘处置.csv'))==48,'空网脚')
    require(len(rows('03_器件选型与BOM/AI14_原生分组对照.csv'))==88,'BOM组')
    print('141 + 557 项来源、复验、回地和电源边界已核，未消除项仍为 HOLD')
    trials = rows('20_实物验证计划/AI14_33项试验卡.csv')
    require(len(trials) == 33 and all(not r[14] and not r[15] and r[16]=='待实物验证' for r in trials), '试验卡')
    print('双源与回灌统计、606 组回流、30 项证据入口相符。仅核现有记录，未运行 EDA，实测 0/33，HOLD')


if __name__ == '__main__':
    try:
        check((Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent).resolve())
    except (OSError, ValueError, KeyError, TypeError, IndexError, csv.Error) as error:
        sys.exit('核验中止，请保留原件并核对解压目录、版本与差异文件。' + str(error))
