from production import *
for n,h in [('Pro21_c50','7fb5999a43079585e440ffdfc515a14f3ea592367660d38de874a7190c85b8ca'),('Link51','313087a1e87572d4c1f5e90cfa6f8d11d3f194e9783d4ce3188a5f0b860b0acd')]:
 assert get(n)['hash']==h,'Different revision. Refresh actual model envelopes, hashes and evidence before acceptance'
 for m in ('erc','input','refill','saved'):
  j=rd('审查/'+n+'/'+m+'.json')
  assert not any(j.get(k)for k in ('violations','ignored_checks','schematic_parity','unconnected_items')) and not any(s['violations'] for s in j.get('sheets',[]))
assert len(rows('审查/板库实层.csv'))==216 and all(r['一致']=='True'for r in rows('审查/板库实层.csv'))
print('R42B reference checks complete / HOLD')
