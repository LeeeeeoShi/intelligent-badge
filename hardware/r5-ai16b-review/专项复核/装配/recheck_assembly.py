"""读取复开的 PCB/SCH JSON 回执和同次 Gerber 解析的 WKB，离线核查电池与屏座。Python 3.10+ 和 Shapely 2.x。"""
from pathlib import Path
import argparse,csv,json
import shapely as sh
def value(path):
    raw=json.loads(Path(path).read_text(encoding='utf-8-sig'))
    return raw.get('value',raw)
def one(p,key):
    a=[o.get('props',{}) for o in p['net']['components'].values()if o.get('props',{}).get('Designator')==key]
    if len(a)!=1:raise ValueError(f'{key} 原理图不是唯一实例')
    return a[0]
def check(pcb,sch,gerber,target):
    layers={k:sh.from_wkb((Path(gerber)/(k+'.wkb')).read_bytes()) for k in ['GBP','GBS','GBL','GTP','GTS','GTL']}
    p=value(pcb);s=value(sch);refs=['J3','J5','J8'];props={r:one(s,r)for r in refs}
    pins={o['props']['Designator']:{str(i):q['net'] for i,q in o['pinInfoMap'].items()}for o in s['net']['components'].values()if o['props']['Designator']in refs}
    issues=[];audit=[]
    def need(ok,text):
        if not ok:issues.append(text)
    j3=props['J3']
    need(j3.get('Add into BOM')=='no' and str(j3.get('Populate','')).lower() in ['no','false','0','dnp','dni'],'J3 未明确排除投料')
    need(props['J8'].get('Add into BOM')=='no','J8 不应当做采购件')
    for r in refs:
        pads=[q for q in p['pads'] if q[0]==r]
        expected={'J3':['1','2','3','4','5'],'J5':[str(i+1)for i in range(18)]+['MP','MP'],'J8':['1','2','3']}[r]
        need(sorted(str(q[1]) for q in pads)==sorted(expected),f'{r} 焊盘集合变化')
        comps=[q for q in p['comps'] if q[0]==r]
        need(len(comps)==1 and comps[0][4]==(1 if r=='J5'else 2),f'{r} 面或实例数变化')
        for _,i,n,x,y in pads:
            i=str(i);x*=.0254;y*=.0254;tag=f'{r}.{i}';key='GT'if r=='J5'else'GB'
            if r in ['J3','J8']and i in ['1','2','3']:
                net=['BAT','GND','NTC_SENS'][int(i)-1];need(n==pins[r].get(i)==net,f'{tag} 极性或网络变化')
            w,h=({'J8':(1.65,2.5),'J3':(1.55,.6)if i in ('1','2','3')else(1.8,1.2),'J5':(.35,.8)if i=='MP'else(.3,.8)})[r]
            win=sh.box(x-w/2,y-h/2,x+w/2,y+h/2)
            copper,mask,paste=[layers[key+k].intersection(win).area for k in 'LSP']
            need(min(copper,mask)>.99*w*h,f'{tag} 露铜区域不完整')
            # 在盘中心两侧加 0.035 mm 检测偏置小窗，不用点采样判定停膏。
            region=layers[key+'P'].intersection(win.buffer(.035))
            if region.is_empty:pw=ph=dx=dy=0
            else:
                a,b,c,d=region.bounds;pw=c-a;ph=d-b;dx=(a+c)/2-x;dy=(b+d)/2-y
            if r=='J5':
                need(len(sh.get_parts(region))==1 and abs(region.area-pw*ph)<.0002 and region.area>0,f'{tag} 非完整矩形膏窗')
            if r!='J5':need(region.area<1e-7,f'{tag} 存在膏窗')
            elif i=='MP':
                need(abs(pw-.15)<.005 and abs(ph-.50)<.005 and max(abs(dx),abs(dy))<.005,f'{tag} 固定片膏窗与图示不符')
            else:
                need(.349<=ph<=.451 and abs(dy+.05)<.005 and abs(dx)<.005 and .0<pw<=.301,f'{tag} 信号膏窗长度或偏置不符')
            def ratio(t):return pw*ph/(2*(pw+ph)*t) if pw+ph else ''
            audit.append([r,i,n,props[r].get('Add into BOM'),props[r].get('Populate',''),*[round(v,5) if isinstance(v,float)else v for v in [x,y,copper,mask,paste,pw,ph,dx,dy,ratio(.10),ratio(.08)]]])
    out=Path(target);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf-8-sig',newline='')as f:
        csv.writer(f).writerows([['位号','脚','网络','进BOM','Populate','Xmm','Ymm','盘内铜mm²','盘内阻焊开窗mm²','盘内膏窗mm²','膏宽','膏长','膏偏X','膏偏Y','100微米面积比','80微米面积比'],*audit])
    print(f'共 {len(audit)} 处，{len(issues)} 项须处理。仅几何与属性复核，未审实际投料、脱模与线束。')
    for note in issues:print(note)
    return int(bool(issues))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('pcb','sch','gerber','output'):parser.add_argument(arg,help={'pcb':'PCB 复开 JSON','sch':'原理图复开 JSON','gerber':'本版 WKB 目录','output':'新 CSV 路径，不覆盖'}[arg])
    o=parser.parse_args();raise SystemExit(check(o.pcb,o.sch,o.gerber,o.output))
