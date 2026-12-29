from production import *
finger=rd('baseline.json')
for name,h in finger.items():assert sha(name)==h,name
save('追溯/工程指纹.csv','文件 SHA256',sorted(finger.items()))
assert len(rows('审查/板库实层.csv'))==216 and all(q['一致']=='True' for q in rows('审查/板库实层.csv'))
assert len(rows('结构/全板实模.csv'))==167
assert len(rows('结构/SD1端子复验.csv'))==12
assert len(rows('结构/折返组合.csv'))==2048
for k in ['Pro21_c50','Link51']:
 for t in rows('审查/'+k+'/唯一窗.csv'):
  assert float(t['净桥'])>.11999
 for t in rows('坐标采购/'+k+'/孔与膏窗.csv'):
  assert float(t['最近窗净距'])>.10469

d=get('Pro21_c50')
assert [q for q in rows('审查/Pro21_c50/位置.csv') if q['Ref']=='SD1'][0]['Val']=='microSD hinge GTFH08131YHR'
assert len(rows('结构/抽卡通道.csv'))==91
assert min(float(q['最小XY间距'])for q in rows('结构/抽卡通道.csv'))>0
layers=rows('结构/层表.csv')
assert abs(max(float(q['底Z'])+float(q['厚度']) for q in layers)-min(float(q['底Z'])for q in layers)-21.71)<1e-6
print('D03 remaining increases',sum(q['状态']=='增加' for q in rows('审查/D回流差异.csv')))
print('R42D digital replay complete. D03 and manufacturing on HOLD.')
