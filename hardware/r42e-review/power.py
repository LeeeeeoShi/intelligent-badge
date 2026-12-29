from production import *
import numpy as np,scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from functools import lru_cache
boundary={(q['引脚'],q['电容']):[[float(q['左']),float(q['上'])],[float(q['右']),float(q['下'])]] for q in rows('审查/供电边界.csv')}
@lru_cache(None)
def netgeo(name,net):
 a=get(name);parts=[[]for _ in range(8)];via=[];pins={}
 for k,num,n,l,x,y,_,_,_,g,_ in a['pads']:
  if n==net:
   pg=geom(g);parts[l].append(pg);pins[k+'.'+num]=(l,x,y,pg)
 for n,l,x,y,u,v,w in a['tracks'].values():
  if n==net:parts[l].append(sh.LineString([(x,y),(u,v)]).buffer(w/2,quad_segs=48))
 for n,x,y,w,d in a['vias'].values():
  if n==net:
   via.append((x,y,d))
   for p in parts:p.append(sh.Point(x,y).buffer(w/2,quad_segs=48))
 geos=[sh.union_all(x) for x in parts]
 for g in geos:sh.prepare(g)
 return geos,via,pins
def build(name,k,j,net,ds):
 g,vias,pins=netgeo(name,net)
 pts=np.array(boundary[k,j]+[list(pins[i][1:3])for i in (k,j)])
 lower,upper=np.rint((np.floor(pts.min(axis=0))-.6)/ds),np.rint((np.ceil(pts.max(axis=0))+.6)/ds)
 x,y=np.mgrid[lower[0]:upper[0]+1,lower[1]:upper[1]+1]*ds
 active=np.array([sh.contains_xy(pg,x,y)for pg in g])
 groups=[];rings=[]
 for u,v,d in vias:
  dist=np.hypot(x-u,y-v)
  if not np.any(dist<=d/2+ds):continue
  active[:,dist<d/2]=False
  rings.append(len(groups))
  for l in range(8):groups.append((l,(dist>=d/2)&(dist<d/2+ds)&active[l]))
 keys=[]
 for pt in [k,j]:
  l,X,Y,pg=pins[pt]
  keys.append(np.array([len(groups)]));groups.append((l,(np.hypot(x-X,y-Y)<=.06)&active[l]))
 ix=np.full_like(active,-1,dtype=int)
 for i,(l,m) in enumerate(groups):assert m.any();ix[l][m]=i
 free=active & (ix<0);ix[free]=np.arange(free.sum())+len(groups)
 lines=[]
 def edge(a,b,k):
  use=(a>=0)&(b>=0)
  lines.extend(zip(a[use],b[use],itertools.repeat(k)))
 for layer in range(8):
  z=ix[layer];edge(z[:-1],z[1:],layer);edge(z[:,:-1],z[:,1:],layer)
 for start in rings:
  for l in range(7):lines.append((start+l,start+l+1,l+8))
 a,b,cat=np.array(lines,dtype=int).T
 m=ix.max()+1
 cc=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(a)),(a,b)),shape=(m,m)),directed=False)[1]
 ok=cc==cc[keys[0][0]]
 if not ok[keys[1]].all():raise ValueError('窗口无通路')
 select=ok[a];mapping=ok.cumsum()-1
 a,b,cat=mapping[a[select]],mapping[b[select]],cat[select];I=np.zeros(ok.sum())
 for sign,k0 in zip([1,-1],keys):I[mapping[k0]]=sign/len(k0)
 result=[]
 for out,inn,wall in [(35,15.2,20),(45,20,25),(25,12,15)]:
  cond=np.array([out]+[inn]*6+[out]+[math.pi*.30*wall/d for d in [.1271,.1252,.1172,.226,.1172,.1252,.1271]])[cat]/17.24
  A=sp.coo_matrix((np.r_[cond,cond,-cond,-cond],(np.r_[a,b,b,a],np.r_[a,b,a,b])),shape=(len(I),len(I))).tocsc()
  U=spsolve(A[1:,1:],I[1:]);result.append(float(U@I[1:]))
 return result

ev=[];counts=[0,0,0];rp=rows('审查/58路孔壁.csv')
assert len(rp)==58
for row in rp:
 k,j,n=[row[t] for t in ['引脚','目标','网络']]
 for z,(value,suffix) in enumerate(zip(build('Pro21_c50',k,j,n,.020),['','厚','薄'])):
  delta=value-float(row['起点'+suffix])
  ev.append([k,j,n,z,float(row['合板'+suffix]),value,value-float(row['合板'+suffix])])
  counts[z]+=int(delta< -1e-6)
save('审查/E供电.csv','引脚 电容 网络 工况 D E 差',ev)
print('58 replay',counts)

boundary['SD1.4','C65.1']=[[83.1,102.7],[92.9,107.2]]
sd=build('Pro21_c50','SD1.4','C65.1','VDD_3V17',.020)
save('审查/SD1供电.csv','起点 终点 标称mV每A 厚铜mV每A 薄铜mV每A',[['SD1.4','C65.1',*sd]])
print('SD1-C65 PCB only mV/A',sd)
