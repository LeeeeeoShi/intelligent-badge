"""Read-only AI16B mask review. python3 verify_cam.py D01 gerbAI16Bproof OUT. Python 3.10+ with Shapely 2."""
import sys,csv,json,hashlib,math
from pathlib import Path
from collections import Counter, defaultdict
import shapely as sh
if not __debug__:raise ValueError("assertions required")
D,G,O=map(Path,sys.argv[1:]);O.mkdir(exist_ok=True,parents=True)
hashes={}
def data(f):
 b=f.read_bytes();hashes[f.name]=hashlib.sha256(b).hexdigest();return b
def load(folder,key):
 f,=D.glob(folder+'_*/AI16B_'+key+'.csv')
 return list(csv.reader(data(f).decode('utf-8-sig').splitlines()))[1:]
def emit(f,rows):
 with (O/(f+'.csv')).open('x',encoding='utf-8-sig',newline='')as z:csv.writer(z).writerows(rows)
def layer(name):
 t=sh.from_wkb(data(G/(name+'.wkb')))
 assert t.is_valid
 return list(t.geoms)
def fmt(x):return round(float(x),8)
def audit(g,idx):
 return [(j,sh.intersection(g,idx.geometries[j]).area) for j in idx.query(g,predicate='intersects')]
assert data(G/'source.sha256').decode().split()[0]=='22f9dfe98b2b6a62a1f435c252a1df3d70ffb370f367da2cf4bc822e4bb02a8a'
pins=load('13','逐盘与实铜');drill=load('16','孔坐标');cct=load('16','铜分量')
raw=json.loads(data(D/'checks/pcbExt16B.json'));xy={v[0]:v[4]for v in raw['comps']}
def pos(ref,net,x,y):return (ref,net,round(x,5),round(y,5))
assert Counter(pos(r+'.'+n,net or '_',x*.0254,y*.0254)for r,n,net,x,y in raw['pads']if n)==Counter(pos(r,n,float(x),float(y))for r,n,_,x,y,*_ in pins)
old=load('16','相邻阻焊窗');old2=load('16','阻焊桥余量')
ccLayers=['GTL','GBL','G1','G2'];shape={k:layer(k)for k in ccLayers};copper=[(k,g)for k in ccLayers for g in shape[k]]
assert len(copper)==len(cct)==1427
for (k,g),r in zip(copper,cct):
 assert k==r[1] and abs(float(r[2])-g.area)<1e-7,(k,r[:3],g.area)
info=[['面','开窗序','原生中心或机械孔','网络','中心Xmm','中心Ymm','开窗面积mm²','裸铜面积mm²未扣钻','相交铜块编号','锡膏面元数','锡膏面积mm²','窗外膏mm²','无铜膏mm²','异块铜占窗mm²','最近异块铜到窗mm','最近异块编号','固定图形净距mm','位号净距mm']]
bridges=[['面','窗A','窗B','D01量距点临近盘A','D01量距点临近盘B','按包含盘A','按包含盘B','网络A','网络B','盘名是否变化','实际窗间隙mm','距0.10mm','距0.15mm','A点X','A点Y','B点X','B点Y']]
pth=Counter();err=[];allpins=Counter();allpaste=Counter();exposed=[]
ps=[['面','膏序','窗序','所在窗包含焊盘','所落铜网','总膏mm²','膏超出阻焊窗mm²','膏无铜支撑mm²','膏铜窗三交mm²','三交占膏面%']]
cs=[['顶铜编号甲','网络甲','顶铜编号乙','网络乙','窗内异网铜净距mm','对应膏面净距mm']]
for side in ['T','B']:
 k='G'+side+'L'
 M,P,F,L=(layer('G'+side+suffix)for suffix in ('S','P','Ofixed','Otext'))
 mi,pi,fi,li,ci=map(sh.STRtree,(M,P,F,L,shape[k]))
 cid0=0 if side=='T'else len(shape['GTL'])
 owners=defaultdict(list)
 for r,n,k0,x,y,idx,z in pins:
  if k0!=k and not r.startswith('J2.'):continue
  a=sh.Point(float(x),float(y))
  ids=mi.query(a,predicate='intersects')
  if len(ids)!=1:err.append((k,r,x,y,ids));continue
  owners[int(ids[0])].append((r,n));allpins[(side,r)]+=1
 for kind,x,y,w,_,_,r in drill:
  if kind=='NPTH':
   for j in mi.query(sh.Point(float(x),float(y)),predicate='intersects'):
    if not owners[j]:owners[j].append((r+'.NPTH','机械孔'))
 for j,g in enumerate(M):
  if not owners[j]:owners[j].append(('无盘心','另查'));print('no-center',side,j,g.bounds)
  r,n=map('/'.join,zip(*owners[j]));a=g.centroid
  copperParts=[(q,v)for q,v in audit(g,ci)if v>1e-10]
  pastes=[(q,v)for q,v in audit(g,pi)if v>1e-10]
  refs=[cid0+q for q,v in copperParts]
  bare=sum(v for _,v in copperParts)
  over=missing=0
  for j1,v in pastes:
   p=P[j1];allpaste[(side,int(j1))]+=1
   over+=max(0,p.area-v)
   missing+=max(0,p.area-sum(t for _,t in audit(p,ci)))
  off=sum(v for q,v in copperParts if cct[cid0+q][4] not in n.split('/') and n not in ('机械孔','_'))
  if len(refs)!=1 or off>1e-9:exposed.append((side,j,r,n,refs,off))
  if side=='T'and j==333:
   assert {rt for rt,nt in owners[j]}=={'U7.'+str(k)for k in range(1,6)}
   for ix,vi in copperParts:
    for jy,vj in copperParts:
     if ix>=jy:continue
     gx=shape[k][ix].intersection(g);gy=shape[k][jy].intersection(g)
     cs.append([ix,cct[ix][4],jy,cct[jy][4],fmt(gx.distance(gy)),fmt(min(P[m].distance(P[nn])for m,_ in pastes for nn,_ in pastes if P[m].intersects(gx)and P[nn].intersects(gy)))])
  for qi,vv in pastes:
   po=P[qi];areas=[(qq+cid0,tt)for qq,tt in audit(po,ci) if tt>1e-10]
   assert len(areas)==1 and areas[0][0] in refs
   sect=po.intersection(g).intersection(shape[k][areas[0][0]-cid0]).area
   ps.append([side,qi,j,r,cct[areas[0][0]][4],fmt(po.area),fmt(max(0,po.area-vv)),fmt(max(0,po.area-areas[0][1])),fmt(sect),fmt(100*sect/po.area)])

  near=min([(g.distance(shape[k][q]),cid0+q)for q in ci.query(g,predicate='dwithin',distance=1.)if cid0+q not in refs],default=('', ''))
  info.append([side,j,r,n,fmt(a.x),fmt(a.y),fmt(g.area),fmt(bare),' '.join(map(str,refs)),len(pastes),fmt(sum(t for q,t in pastes)),fmt(over),fmt(missing),fmt(off),fmt(near[0])if near[0]!=''else '',near[1],fmt(g.distance(F[fi.nearest(g)])),fmt(g.distance(L[li.nearest(g)]))])
 for u,v in zip(old,old2):
  if u[0]!=side:continue
  assert u[:4]==v[:4]and u[-2:]==v[4:6]
  i,j=map(int,u[1:3]);gap=M[i].distance(M[j]);assert abs(gap-float(u[3]))<1e-7
  (ri,ni),(rj,nj)=owners[i][0],owners[j][0]
  bridges.append([side,i,j,*u[-2:],ri,rj,ni,nj,'是'if [ri,rj]!=u[-2:]else '否',fmt(gap),fmt(gap-.1),fmt(gap-.15),*u[4:8]])
 known={tuple(map(int,r[1:3]))for r in old if r[0]==side}
 for i,g in enumerate(M):
  for j in mi.query(g,predicate='dwithin',distance=.20000001):
   if j<=i or (i,j)in known:continue
   gap=fmt(g.distance(M[j]));assert gap==.2
   (ri,ni),(rj,nj)=owners[i][0],owners[j][0]
   p,q=list(sh.shortest_line(g,M[j]).coords)
   bridges.append([side,i,j,'','',ri,rj,ni,nj,'边界补列',gap,.1,.05,*p,*q])
 print('owner multiplicities' ,side,Counter(len(v)for v in owners.values()))
print('unassigned',err[:10],len(err),'paste',len(allpaste),Counter(allpaste.values()),'off',len(exposed),exposed[:10])
print('mask',len(info)-1,Counter((r[0],r[9])for r in info[1:]),'outside paste',sum(q[11]>0 for q in info[1:]),'missing metal',sum(q[12]>0 for q in info[1:]))
print('bridges',len(bridges)-1,Counter(q[9]for q in bridges[1:]),'below .1',Counter(q[9]for q in bridges[1:]if q[10]<.1))
emit('01_逐窗铜膏与丝印复算',info);emit('02_阻焊桥归属复查',[bridges[0]]+sorted(bridges[1:],key=lambda v:(v[10],v[0],v[1])))

assert not err and len(allpaste)==703 and max(allpaste.values())==1 and len(exposed)==1 and len(cs)==4
assert len(info)==762 and len(bridges)==260
emit('03_逐膏面铜与开窗重合',ps);emit('04_U7共窗异网铜与膏净距',cs)
print(cs, 'min cover',min(ps[1:],key=lambda q:q[-1]))
print('paste counts >0.001mm²',sum(a[6]>.001 for a in ps[1:]),sum(a[7]>.001 for a in ps[1:]))
rings=[['类别','网或位号','孔X','孔Y','孔径mm','层','盘层序','名义铜环径向最小值mm','非本铜块至钻边最小mm_仅查1mm','最近铜网','孔扣除后残铜mm²_仅J1定位']]
for ix,k in enumerate(ccLayers):
 ci=sh.STRtree(shape[k]);prefix=sum(len(shape[kk])for kk in ccLayers[:ix])
 for kind,x,y,w,_,_,ref in drill:
  x,y,w=map(float,(x,y,w));pt=sh.Point(x,y)
  ids=ci.query(pt,predicate='intersects')
  assert len(ids)<=1
  if kind=='PTH':assert len(ids)==1 or k in ('G1','G2')
  no='';ring='';resid=''
  if len(ids):
   p=ids[0];no=prefix+p;gg=shape[k][p]
   if kind=='PTH':
    assert cct[no][4]==ref
    ring=fmt(gg.boundary.distance(pt)-w/2)
   else:
    assert ref=='J1' and cct[no][4]==''
    resid=fmt(gg.difference(pt.buffer(w/2,quad_segs=256)).area)
  other=min([(shape[k][q].distance(pt)-w/2,cct[prefix+q][4])for q in ci.query(pt,predicate='dwithin',distance=1+w/2)if q not in ids],default=(None,''))
  rings.append([kind,ref,x,y,w,k,no,ring,fmt(other[0])if other[0]!=None else '',other[1],resid])
assert len(rings)==1877 and sum(r[7]!=''for r in rings[1:])==1856
print('ring',min((r for r in rings[1:] if r[7]!=''),key=lambda r:r[7]),'min adjacent',min((r for r in rings[1:] if r[8]!=''),key=lambda r:r[8]),'NPTH residues',Counter(r[-1]for r in rings[1:] if r[-1]!=''))
emit('05_四层孔环与非本铜净距',rings)
emit('06_源文件指纹',[['文件名','SHA256']]+sorted(hashes.items()))
