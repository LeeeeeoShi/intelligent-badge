from production import *
d=get('Pro21_c50')
def pair(k):
 return [next(q[2]for q in d['pads'] if q[0]==k and q[1]==i)for i in ['1','2']]
vals=[]
for label,hi,lo,sense in [('HOT_REF','R77','R78','R76'),('COLD_REF','R79','R80','R76'),('CE_CTRL','R15','R85',None),('INPUT_OVP','R95','R96',None),('FB','R23','R24',None)]:
 print(label,pair(hi),pair(lo))
 assert label in pair(hi) and sorted(pair(lo))==sorted([label,"GND"])
 def R(k):return float(d['fp'][k][5].split()[0].lower().replace('k','.').strip('.'))
 A,B=R(hi),R(lo)
 for t in [0,.01]:
  h=[B*v/(A*u+B*v) for u,v in itertools.product((1-t,1+t),repeat=2)]
  nt=[R(sense)*w*B*v/A/u for u,v,w in itertools.product((1-t,1+t),repeat=3)] if sense else ['']
  vals.append([label,next(x for x in pair(hi)if x!=label),hi,lo,t,min(h),max(h),min(nt),max(nt)])
save('审查/分压.csv','节点 源 上 下 电阻独立偏差情景 分压低 分压高 等效NTC低k 等效NTC高k',vals)
for k in ('J5','J6','J7','J3','H2'):
 print(k,d['fp'][k])
print('D02 max',max((float(q['合板']),q['引脚'])for q in rows('审查/58路孔壁.csv')))
print('fold',[(f,min(float(q[f])for q in rows('结构/折返组合.csv')))for f in ['北直','斜直','尾直','降直']])
print('rule',[(n,rd(P('工程')/n/(n+'.kicad_pro'))['board']['design_settings'].get('drc_exclusions',[]))for n in ['Pro21_c50','Link51']])
