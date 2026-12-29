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
 for i in range(8):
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
  for (x,y),(a,b),w in groups['VSYS',2]:
   if x!=a:continue
   for (u,v),(h,k),r in groups[net,0 if 'COLD' in net else 5]:
    if u!=h or abs(x-u)>=(r+w)/2:continue
    low=max(min(v,k),min(y,b));high=min(max(v,k),max(y,b))
    if low<high:spans.append((low,high))
  m=[]
  for i,j in sorted(spans):
   if m and i<=m[-1][1]:m[-1][1]=max(m[-1][1],j)
   else:m.append([i,j])
  print(name,net,m,max([j-i for i,j in m] or [0]))
 print(name,'VSYS',out['VSYS',2,1,0],len(out))
 return out

a=rows('审查/D回流差异.csv')
layers=[0,2,5,7]
b=run('Pro21_c50')
out=[]
for q in a:
 n=q['网络'];i,j,l=[int(q[x])for x in ('层','参考层','横向')]
 k=(n,layers[i],layers[i]+j-i,l)
 e=b.get(k)
 if not e:
  assert not q['D累计']
  out.append([n,i,j,l,*k[1:3],q['C累计'],q['C最长'],'','','','','转层或移除',0]);continue
 def worse(col):
  return q[col+'累计'] and max(e[0]-float(q[col+'累计']),e[1]-float(q[col+'最长']))>1e-6
 out.append([n,i,j,l,*k[1:3],q['C累计'],q['C最长'],q['D累计'],q['D最长'],*e,'新增' if not q['C累计']else '退化' if worse('C') else '未退化',int(q['状态']=='增加')])
assert len(b)==sum(1 for v in out if v[10]!='')
save('审查/E回流.csv','网络 旧层 旧参考 横向 E层 E参考 C累计 C最长 D累计 D最长 E累计 E最长 对C 相对C曾退化',out)
print('E cases',len(b),collections.Counter((v[-2],v[-1])for v in out))
print(collections.Counter(v[0] for v in out if v[-2]=='退化'))
