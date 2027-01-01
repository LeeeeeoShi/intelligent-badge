"""Read-only check of an extracted AI13 D01 review bundle. Python 3.9+, standard library."""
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
    main = read_manifest(root / '22_工程快照/R5-13_AI13.sha256', native / 'revAI13')
    link = rows('19_最终验收/AI13_Link51保护核验.csv')
    protected = {native / 'R5-Link51-1229B' / k: value for k, value in link}
    require(len(main) == 23 and len(protected) == 7 and main | set(protected) <= manifest, '原生清单')
    for f, expected in protected.items():
        require(digest(f) == expected, str(f))
    print('SHA256 OK', len(manifest), '项。主板 23 文件，Link51 7 文件')
    r = receipt('repourAI13h')
    require(r['ss'] == [['P' + str(i), True] for i in range(1, 19)] and r['saved']
            and r['preStrict'] and r['strict'] and r['rebuilt'] == 2
            and clean(r['before']) and clean(r['detail']), '保存与重铺记录')
    require(receipt('layerExt13') == [[1, 2, 15, 16], [['GND', 15], ['GND', 16]]], '层与铺铜')
    prior = None
    for suffix in ('AI13', 'Ext13'):
        s, p = receipt('sch' + suffix), receipt('pcb' + suffix)
        require(s['id'] == p['id'] and s['ready']['ok'] and s['pass'] and not s['drc']
                and [a[0] for a in s['pages']] == [a[0] for a in r['ss']], suffix + ' ERC')
        require(p['pass'] and clean(p['detail']) and p['counts'] == [221, 3608, 459, 2]
                and not p['rats'] and p['pages'] and not p['pages'][-1]['hasMore']
                and all(a['total'] == 0 and not a['items'] for a in p['pages']), suffix + ' DRC/飞线')
        dev = {v['props']['Designator']: v for v in s['net']['components'].values()}
        pins = {(d, k): v['net'] for d, c in dev.items() for k, v in c['pinInfoMap'].items()}
        pads = [(d, k, n) for d, k, n, *_ in p['pads'] if k]
        require(len(dev) == len(p['comps']) == 221 and len(pins) == 721 and len(pads) == 736
                and len(p['pads']) == 738 and set(pins) == {(d, k) for d, k, n in pads}
                and all(pins[d, k] == n for d, k, n in pads), suffix + ' 图板逐脚')
        require(dev['R91']['props']['Populate'] == 'DNP' and dev['R91']['props']['Add into BOM'] == 'no'
                and sum(v['props']['Add into BOM'] == 'yes' for v in dev.values()) == 191, 'R91/BOM')
        require(dev['C56']['props']['Supplier Part'] == 'C3864106'
                and dev['C56']['props']['Value'] == '9.1nF'
                and dev['R87']['props']['Supplier Part'] == 'C23188'
                and dev['R88']['props']['Supplier Part'] == 'C25971'
                and dev['R87']['props']['Value'] == '5.62kΩ'
                and dev['R88']['props']['Value'] == '4.53kΩ'
                and all((dev[r]['props']['Supplier Part'],dev[r]['props']['Value'])==expected
                        for r,expected in {'R15':('C4216','33kΩ'),'R85':('C23254','82kΩ'),'C105':('C19110','2.2uF')}.items())
                and dev['R116']['props']['Supplier Part'] == 'C25779'
                and dev['R116']['props']['Value'] == '33kΩ', 'C56、R87、R88 和 R116')
        critical = {'R15':{1:'CE_CTRL',2:'CHG_IN'},'R85':{1:'CE_CTRL',2:'GND'},'C105':{1:'BRIDGE_3V3',2:'GND'},'U24': {1:'CC_DUAL',2:'CC_DUAL',8:'DOCK_SENSE',9:'BRIDGE_DETECT',14:'DOCK_OK_N'},
                    'U34': {1:'CC1',2:'CC2',3:'GND',4:'TC_VBUS_DET',5:'',7:'TYPEC_OK_N',11:'GND',12:'BRIDGE_3V3'},
                    'U35': {1:'TYPEC_OK_N',3:'BRIDGE_3V3',4:'CC_ACCEPT',6:'CC_DUAL'},
                    'Q9': {1:'BRIDGE_OK',2:'USB_HOLD',3:'EN1'},'U4': {5:'EN2',6:'EN1'},
                    'R87': {1:'USB_FUSED',2:'BRIDGE_DETECT'}, 'R88': {1:'BRIDGE_DETECT',2:'GND'}, 'R91': {1:'CONFIG_N',2:'USB_HOLD'},'R116': {1:'DOCK_SENSE',2:'GND'},
                    'U5': {3:'GND',8:'GND'}, 'C222': {2:'GND'}}
        for ref, mp in critical.items():
            for idx, net in mp.items():
                require(pins[ref, str(idx)] == net, ref + '.' + str(idx))
        state = (pins, sorted(p['pads']), sorted(p['comps']))
        require(prior is None or prior == state, '两次复开不一致')
        prior = state
    print('两处重铺、18 页保存、本机和外盘复开回执一致，721 键与 736 编号盘相符')
    fmt = [receipt('AI13valid' + Path(r[0]).stem)['summary'] for r in rows('13_电气检查/AI13_文件格式.csv')]
    require(len(fmt) == 20 and [sum(x[k] for x in fmt) for k in ('error','warning','info')] == [0,19,19], '格式检查')
    by_net, by_component = defaultdict(set), defaultdict(list)
    copper = rows('13_电气检查/AI13_逐盘与实铜.csv')
    require(Counter((r[0],r[1]) for r in copper) == Counter((d+'.'+k,n or '_') for d,k,n in pads), '铜表与盘表')
    for pad, net, *_, component in copper:
        by_component[component].append(net)
        if net != '_':
            by_net[net].add(component)
    require(len(by_net) == 124 and all(len(c) == 1 for c in by_net.values()), '网络分裂')
    require(all(len(set(v)) == 1 and ('_' not in v or len(v) == 1) for v in by_component.values()), '混网或空网共铜')
    old = rows('21_问题与整改/AI13_97条回归.csv')
    require(len(old) == 97 and {int(r[0]) for r in old} == set(range(1,98))
            and all(r[1] in by_net and r[11] == '0' and r[-1] == r[1] for r in old), '97 项回归')
    l = receipt('Link51-archive')
    require(len(l['comps']) == 18 and len(l['pads']) == 57 and not l['rat']['total'] and clean(l['drc']), 'Link51 归档')
    print('逐文件格式结果 0 错误、19 警告、19 信息。铜表 124 网，历史 97 项。Link51 归档 57 盘')
    power = rows('06_供电与功耗/AI13_双源静态792.csv')
    require(Counter(r[-1] for r in power) == {'11':616,'10':112,'掉电':64}, '双源模型')
    leak = rows('06_供电与功耗/AI13_残压与回灌.csv')
    subset = [r for r in leak if float(r[-2]) == 100]
    require(len(leak) == 20736 and len(subset) == 1728 and sum(r[-1]=='无法越阈' for r in subset) == 0, '回灌模型')
    for current, blocked in ((0,0), (70,0), (100,0), (125,0), (150,0)):
        subset = [r for r in leak if float(r[-2]) == current]
        require(len(subset)==1728 and sum(r[-1]=='无法越阈' for r in subset)==blocked, '交越 ' + str(current))
    weak = rows('06_供电与功耗/AI13_弱底座与内下拉开路.csv')
    require(len(weak)==128 and any(r[:5]==['210','开路','4','576','72'] for r in weak), '弱源反例')
    lock = rows('06_供电与功耗/AI13_底座闭锁与D10故障.csv')
    require(len(lock)==432 and all(int(r[4])==32 for r in lock)
            and any(r[:3]==['4','5.5','100'] and int(r[7])==0 for r in lock), '欠压与检测下拉')
    poses = rows('17_坐标与采购审核/AI13_对照AI09位号与物料.csv')
    require(len(poses)==221 and all(r[13:15]==['True','True'] for r in poses)
            and {r[0] for r in poses if r[-1]=='True'}=={'R116','C56','R87','R88','C105','R15','R85'}, '物料和位姿')
    holes = rows('16_制造工艺检查/AI13_孔坐标.csv')
    require(Counter(r[0] for r in holes)=={'PTH':465, 'NPTH':5}, '钻孔')
    ann = rows('16_制造工艺检查/AI13_逐孔对阻焊开窗.csv')
    require(Counter(r[0] for r in ann)=={'T':459, 'B':459} and
            all(float(r[8])>=0.165 and float(r[9])>0 and float(r[11])==0 for r in ann), '逐孔阻焊')
    for x,y in [(6.925,-3.57),(-25.875,4.16)]:
        require(all(sum(r[0]==side and r[1]=='GND' and abs(float(r[2])-x)<.002 and
                    abs(float(r[3])-y)<.002 for r in ann)==1 for side in 'TB'), '移动地孔')
    paste = rows('16_制造工艺检查/AI13_锡膏面积比.csv')
    require(len(paste)==691 and all(float(r[-1])==0 for r in paste), '孔膏交叠')
    require(len(rows('16_制造工艺检查/AI13_固定轮廓压窗.csv'))==10, '保留固定轮廓问题')
    now = rows('14_回流与信号完整性/AI13_相较AI09回流.csv')
    require(len(now)==600 and Counter(r[-1] for r in now)=={'持平':597,'增加':3} and all(r[:3]==['VDD_3V17','L4','L3'] for r in now if r[-1]=='增加'), 'AI09 回流差')
    print('五处换料、关键脚网、地孔与开窗、欠压及回灌反例核验相符')
    gaps = rows('14_回流与信号完整性/AI13_相较AI06回流.csv')
    require(Counter(r[-1] for r in gaps) == {'持平':590,'增加':8,'减小':2}, '回流投影')
    stages = rows('19_最终验收/AI13_30项阶段检查.csv')
    require(len(stages) == 30 and all((root / r[4]).resolve() in manifest for r in stages), '验收依据')
    require(Counter(r[2] for r in stages) == {'通过':5,'已整改':6,'未解决':9,'待供方确认':5,'待板厂回参':2,'待实物验证':3}, '阶段状态')
    feedback = rows('review.csv')
    require(len(feedback)==30 and all(len(f)==20 and int(f[0])==int(r[0]) and f[2]==r[2] and f[5]==r[4]
                  for f,r in zip(feedback,stages)), '反馈表与30项证据')
    scope = rows('19_最终验收/AI13_824项逐条复核.csv')
    index = rows('19_最终验收/AI13_独立项复核索引.csv')
    answer = {r[0]:r for r in index}
    require(len(index)==len(answer)==1005 and len(scope)==len({r[0] for r in scope})==824, '824个原行号')
    for r in scope:
        require(answer[r[0]][4:6]==[r[4],r[7]] and len(r[10])==64, '索引 ' + r[0])
        file = (root/r[7]).resolve()
        require(file in manifest and digest(file)==r[9] and r[14:]==['','',''], '原条目证据 ' + r[0])
    require(Counter(r[4] for r in scope)=={'部分有据':129,'发现风险':141,'待供方资料':140,'待验证':115,
        '待工艺回参':92,'待人工复核':81,'说明或表头':45,'本版不适用':40,'限定项核符':41},'逐项统计')
    tp = rows('17_坐标与采购审核/AI13_测点两批避让.csv')
    require(Counter(r[5]for r in tp)=={'1':17,'2':8} and all(float(r[6])>=2 for r in tp), '两批TP')
    panels = rows('16_制造工艺检查/AI13_逐层对比AI12.csv')
    require(len(panels)==11 and {r[0] for r in panels if float(r[3])>=1e-5}=={'GTL','GBL','G1','G2'}, '制造层差')
    compare = rows('06_供电与功耗/AI13_切换延迟对照.csv')
    require(len(compare)==192 and {int(r[2]):int(r[-1])for r in compare if r[0]=='AI13' and r[1]=='4' and r[3]=='开路'} ==
            {0:0,100:0,125:0,150:0,155:0,160:0,175:0,200:0,205:0,210:72,225:504,250:576},'弱底座反例')
    starts = rows('06_供电与功耗/AI13_启动与寄生边界.csv')
    require(len(starts)==1620 and sum(r[11]=='False'for r in starts)==135,'SS寄生')
    print('824 原行及证据、1005 项索引、两批测点、制造层、弱源与启动边界核符')
    tracked = {}
    for size,title,limited in [(143,'143项风险处置',2),(572,'572项补证复查',15)]:
        group = rows('19_最终验收/AI13_'+title+'.csv')
        require(len(group)==size and sum(r[5]=='限定项核符' for r in group)==limited,title)
        for r in group:
            require(r[0] not in tracked and r[12:]==['','',''] and answer[r[0]][4:6]==[r[5],r[8]], '分表行 '+r[0])
            require(all((root/r[x]).resolve() in manifest for x in (8,10)), '主次证据 '+r[0])
            tracked[r[0]]=r
    require(len(tracked)==715 and all(tracked[r[0]][11]==r[10] for r in scope if r[0] in tracked),'715条来源')
    require(Counter(r[4] for r in tracked.values())=={'发现风险':143,'待供方资料':140,'部分有据':144,
            '待验证':115,'待工艺回参':92,'待人工复核':81},'原集合分布')
    via = rows('14_回流与信号完整性/AI13_逐孔回地变化.csv')
    require(len(via)==302 and sum(float(r[5])>.001 for r in via)==10 and min(float(r[5]) for r in via)>=-1e-5,'地孔')
    stages_e=receipt('AI13e')
    require([r['errorType'] for r in stages_e['pre']['violations']]==['Safe Spacing']*2 and clean(stages_e['detail'])
            and clean(receipt('AI13f')['detail']), '重铺前后轨迹')
    power = rows('06_供电与功耗/AI13_启动电荷守恒.csv')
    require(len(power)==10206 and max(float(r[-1]) for r in power)<1e-6,'电荷误差')
    for version,t,count in [('AI12',.2,54),('AI13',.2,0),('AI13',.1,54)]:
        part=[r for r in power if r[0]==version and float(r[3])==t and r[6:8]==['25','0']]
        require(len(part)==81 and sum(float(r[10])>100 for r in part)==count,'启动窗口 '+version)
    flow = rows('06_供电与功耗/AI13_双源分流KCL.csv')
    require(len(flow)==2970 and max(float(r[9]) for r in flow)<1e-4,'KCL')
    require(len(rows('07_GPIO与接口/AI13_空网逐盘处置.csv'))==48,'空网脚')
    require(len(rows('03_器件选型与BOM/AI13_原生分组对照.csv'))==86,'BOM组')
    print('143 + 572 项来源、复验、回地和电源边界已核，未消除项仍为 HOLD')
    trials = rows('20_实物验证计划/AI13_33项试验卡.csv')
    require(len(trials) == 33 and all(not r[14] and not r[15] and r[16]=='待实物验证' for r in trials), '试验卡')
    print('双源与回灌统计、600 组回流、30 项证据入口相符。仅核现有记录，未运行 EDA，实测 0/33，HOLD')


if __name__ == '__main__':
    try:
        check((Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent).resolve())
    except (OSError, ValueError, KeyError, TypeError, IndexError, csv.Error) as error:
        sys.exit('核验中止，请保留原件并核对解压目录、版本与差异文件。' + str(error))
