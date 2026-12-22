"""C44 的直流趋势估计，不能替代最大漏电、瞬态与 USB 口电流验证。"""
import csv, itertools, xml.etree.ElementTree as ET
from pathlib import Path
import re
p=Path(__file__).resolve().parent
x=ET.parse(p/'net.xml')
r={t.get('ref'):t.findtext('value') for t in x.findall('.//components/comp')}
def k(ref):
    return float(re.match(r'^([\d.]+)k',r[ref]).group(1))
a,b,c=map(k,['R14','R91','R107'])
assert (a,b,c)==(10.,10.,33.)
for n,expect in {'EN2':{'R14.2','R91.1','R107.1','U4.5'},'USB_HOLD':{'R107.2','U4.6','U24.1','U24.2','U24.13','U24.14'}}.items():
    assert {t.get('ref')+'.'+t.get('pin') for t in x.findall('.//nets/net[@name="'+n+'"]/node')}==expect
def sample(v,pull,da=1,db=1,dc=1):
    # U4 每个 EN 等效下拉约 285k。拉低工况取理想 0V，释放工况暂不计比较器漏电。
    g=1/(a*da)+1/(b*db)+1/285+1/(c*dc+(0 if pull else 285))
    e2=v/(a*da)/g
    e1=0 if pull else e2*285/(285+c*dc)
    return e2,e1
with (p/'EN_静态复算.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['假设CHG_IN V','U24开漏输出','EN2典型V','EN1典型V','EN2低端V 仅外阻容差','EN1低端V 仅外阻容差','EN2高端V 仅外阻容差','EN1高端V 仅外阻容差'])
    for v,pull in itertools.product([3.8,4.,4.5,5.,5.25],[True,False]):
        l=list(zip(*(sample(v,pull,*q) for q in itertools.product([.99,1.01],repeat=3))))
        w.writerow([v,'任一拉低' if pull else '全部释放',*[round(i,4) for i in (*sample(v,pull),*map(min,l),*map(max,l))]])
