from production import *
finger=rd('baseline.json')
for name,h in finger.items():assert sha(name)==h,name
save('追溯/工程指纹.csv','文件 SHA256',sorted(finger.items()))
assert len(rows('审查/板库实层.csv'))==216 and all(q['一致']=='True' for q in rows('审查/板库实层.csv'))
assert len(rows('结构/全板实模.csv'))==167
assert len(rows('结构/SD1端子复验.csv'))==14
assert len(rows('结构/折返组合.csv'))==2048
for k in ['Pro21_c50','Link51']:
 for t in rows('审查/'+k+'/唯一窗.csv'):
  assert float(t['净桥'])>.11999
 for t in rows('坐标采购/'+k+'/孔与膏窗.csv'):
  assert float(t['最近窗净距'])>.10469
print('R42C replay complete. HOLD.')
