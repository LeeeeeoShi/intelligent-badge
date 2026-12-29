import numpy as np
from production import *
from collections import defaultdict
def chains(tr):
 g=defaultdict(list)
 for j,(p,q,w)in enumerate(tr):
  g[p].append((j,q,w));g[q].append((j,p,w))
 used=set()
 for start in sorted(g,key=lambda p:(len(g[p])==2,p)):
  for j,to,w in g[start]:
   if j in used:continue
   u=start;seq=[]
   while j not in used:
    used.add(j);seq.append((u,to,w))
    u=to
    if len(g[u])!=2:break
    j,to,w=next(e for e in g[u] if e[0]!=j)
   yield seq
def run(name):
 d=get(name);groups=defaultdict(list);ground={}
 for i in range(4):
  ground[i]=sh.union_all([geom(v)for l,n,v in d['fills']if i==l and n=='GND']);sh.prepare(ground[i])
 for n,i,x,y,u,v,w in d['tracks'].values():
  groups[n,i].append(((x,y),(u,v),w))
 out={}
 for (net,l),tr in groups.items():
  for m in (l-1,l+1):
   if m not in ground:continue
   for sign in [-1,0,1]:
    total=longest=0
    for seq in chains(tr):
     carry=0
     for p,q,w in seq:
      length=math.dist(p,q)
      if length<1e-9:continue
      dx=(p[1]-q[1])*.5*w*sign/length;dy=(q[0]-p[0])*.5*w*sign/length
      line=sh.LineString([(x+dx,y+dy)for x,y in [p,q]])
      if ground[m].covers(line):carry=0;continue
      cuts=line.difference(ground[m]);spans=[]
      for part in sh.get_parts(cuts):
       if part.length<1e-9:continue
       i,j=[line.project(sh.Point(x))for x in [part.coords[0],part.coords[-1]]];spans.append(sorted([i,j]))
      end=0
      for i,j in sorted(spans):
       carry=(carry if i-end<1e-7 else 0)+j-i
       total+=j-i;longest=max(carry,longest);end=j
      if end<length-1e-7:carry=0
    out[net,l,m,sign]=(total,longest)
 for net in ['TEMP_HOT_OK','TEMP_COLD_OK']:
  spans=[]
  for (x,y),(a,b),w in groups['VSYS',1]:
   if x!=a:continue
   for (u,v),(h,k),r in groups[net,0 if 'COLD' in net else 2]:
    if u!=h or abs(x-u)>=(r+w)/2:continue
    low=max(min(v,k),min(y,b));high=min(max(v,k),max(y,b))
    if low<high:spans.append((low,high))
  m=[]
  for i,j in sorted(spans):
   if m and i<=m[-1][1]:m[-1][1]=max(m[-1][1],j)
   else:m.append([i,j])
  print(name,net,m,max([j-i for i,j in m] or [0]))
 print(name,'VSYS',out['VSYS',1,0,0],len(out))
 return out

a=rows('审查/全部回流.csv');b=run('Pro21_c50')
A={(q['网络'],int(q['层']),int(q['参考层']),int(q['横向'])):q for q in a}
delta=[];mx={}
for k in sorted(set(A)|set(b)):
 q=A.get(k);h=None if q is None else [float(q['新累计']),float(q['新最长'])]
 r=b.get(k)
 delta.append([*k,*(h or ['','']),*(r or ['','']),*(np.subtract(r,h) if h and r else ['','']),'新增' if not h else '转层或移除' if not r else '增加' if max(np.subtract(r,h))>1e-6 else '减少' if min(np.subtract(r,h))< -1e-6 else '持平'])
 if r and k[3]==0 and k[1]==3 and k[0].startswith('SD_'):print(k[0],tuple(round(x,3)for x in r))
save('审查/D回流差异.csv','网络 层 参考层 横向 C累计 C最长 D累计 D最长 累计差 最长差 状态',delta)
print('return',len(a),len(b),collections.Counter(q[-1]for q in delta))
for i in [8,9]:
 print(i,sorted([(round(v[i],3),*v[:3])for v in delta if v[-1]=='增加' and v[3]==0],reverse=True)[:10])
assert len(a)==1074 and len(A)==len(a)

assert rows('追溯/预期回流.csv')==rows('审查/D回流差异.csv')
gaps=[r for r in delta if r[-1]=='增加']
if gaps:print('D03 BLOCKED',len(gaps),'projected return metrics worse. No release.')
