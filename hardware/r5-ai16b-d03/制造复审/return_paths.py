"""Rebuild offset paths using the same traversal as D01. Independently check total gap by intersection length."""
from pathlib import Path
from collections import defaultdict
import shapely as sh
import json,math,zipfile,csv,sys
if not __debug__:raise RuntimeError("assertions required")
D,C,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
def rows(p):
 with next(D.glob(p)).open(encoding="utf-8-sig")as t:return list(csv.reader(t))[1:]
def save(n,arr):
 with (O/(n+".csv")).open("x",encoding="utf-8-sig",newline="")as f:csv.writer(f).writerows(arr)
Z=zipfile.ZipFile(D/"R5-AI16B-review-HOLD.zip")
def parse(name):
 pages={}
 for raw in Z.read(name).decode('utf-8-sig').splitlines():
  if not raw:continue
  a,b=raw.split('||',1);head=json.loads(a);kind=head['type'];key=(kind,head.get('id'));b=b.removesuffix('|')
  value=json.loads(b)if b else None
  if kind=='DOCHEAD':
   live={};pages[value['uuid']]=live
  if value is not None:live[key]=value
  else:live.pop(key,None)
 return pages,live

_,live=parse(next(n for n in Z.namelist()if n.endswith("R5-Main-1229B/pcb/PCB1.epcb2")))
G={};nets=defaultdict(list)
for z in [1,2]:
 ext="G"+str(z)
 copper=list(sh.from_wkb((C/(ext+".wkb")).read_bytes()).geoms)
 tags=[r for r in rows("16*/AI16B_铜分量.csv") if r[1]==ext]
 assert len(tags)==len(copper) and all(abs(float(r[2])-p.area)<1e-7 for r,p in zip(tags,copper))
 G[z]=sh.union_all([p for r,p in zip(tags,copper) if r[4]=="GND"]);sh.prepare(G[z])
vias=[]
for (k,i),o in live.items():
 if k=="LINE":
  nets[o["netName"],o["layerId"]].append(tuple(tuple(o[t+c]*.0254 for c in "XY") for t in ["start","end"])+(o["width"]*.0254,))
 if k=="VIA":vias.append((o["netName"],o["centerX"]*.0254,o["centerY"]*.0254))
assert len(vias)==458 and sum(map(len,nets.values()))==3652
res={(r[0],r[1],int(r[3])):r for r in rows("14*/*相较AI15回流.csv")}
out=[["网","面","偏移","线长mm","缺口累计mm","最长连续缺口mm","相交反算累计mm","与AI15累计差mm","与AI15最长差mm"]]
def chains(seq):
 edges=defaultdict(list);visited=set()
 for i,(a,b,w)in enumerate(seq):edges[a].append((i,b,w));edges[b].append((i,a,w))
 for a in sorted(edges,key=lambda p:(len(edges[p])==2,p)):
  for i,b,w in edges[a]:
   if i in visited:continue
   path=[];u=a
   while i not in visited:
    path.append((u,b,w));visited.add(i);u=b
    if len(edges[u])!=2:break
    i,b,w=next(t for t in edges[u] if t[0]!=i)
   yield path
for (n,z),seq in sorted(nets.items()):
 if n=='GND' or z not in (1,2):continue
 for offset in [-1,0,1]:
  total=worst=length=ind=0
  for path in chains(seq):
   carry=0
   for p,q,w in path:
    d=math.dist(p,q)
    if d<1e-8:continue
    length+=d
    sx=(p[1]-q[1])*offset*w/(2*d);sy=(q[0]-p[0])*offset*w/(2*d)
    ray=sh.LineString([(x+sx,y+sy)for x,y in (p,q)])
    if G[z].covers(ray):carry=0;continue
    ind+=d-ray.intersection(G[z]).length
    gaps=[]
    for ln in sh.get_parts(ray.difference(G[z])):
     if ln.length<1e-9:continue
     spans=sorted(ray.project(sh.Point(a)) for a in (ln.coords[0],ln.coords[-1]));gaps.append(spans)
    end=0
    for a,b in sorted(gaps):
     carry=b-a+(carry if a-end<1e-7 else 0);end=b;worst=max(worst,carry);total+=b-a
    if end<d-1e-7:carry=0
  key=(n,'L1' if z==1 else 'L4',offset)
  r=res.pop(key)
  assert abs(ind-total)<1e-6 and max(abs(a-float(b)) for a,b in zip([length,total,worst],r[7:10]))<1e-6,key
  dt,dw=total-float(r[5]),worst-float(r[6])
  assert max(abs(dt),abs(dw))<.001
  out.append([*key,*[round(x,8) for x in [length,total,worst,ind,dt,dw]]])
assert not res and len(out)==607
save('07_逐线地参考复投影',out)
a=rows("14*/*换层回地.csv")
out=[['网','X','Y','最近地孔X','最近地孔Y','孔心距离mm']]
for n,x,y in vias:
 if n=="GND":continue
 d,u,v=min((math.hypot(x-i,y-j),i,j) for q,i,j in vias if q=="GND")
 r,=[r for r in a if r[0]==n and math.dist((x,y),list(map(float,r[1:3])))<.00001]
 assert abs(float(r[5])-d)<1e-7
 out.append([n,*[round(s,7)for s in (x,y,u,v,d)]])
assert len(out)-1==len(a)
save('08_换层与地孔复距',out)
print('606 projections',len(a),'vias',max(out[1:],key=lambda r:r[-1]))
