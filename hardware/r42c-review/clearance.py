from mesh import *
import fit as f
d=get('Pro21_c50');fp=d['fp'];p=loadmesh('c.glb',fp)
missing={k for k,v in fp.items() if not v[-1]}-set(p)
assert not missing,missing
print('refs',len(p)-1)
base=f.pieces
T=[];parts={};actual=[]
for ref,groups in p.items():
 if ref=='PCB':continue
 s=fp[ref][0]
 for j,v in enumerate(groups):
  v[:,:,2]+= -1.0132 if s=='F' else -.915
  g=silhouette(v);x,y,z,u,w,h=bounds(v)
  T.append([ref,j,g,z,h])
  if ref=='SD1':print('SD1',j,bounds(v))
 t=np.vstack(groups);actual.append([ref,s,len(groups),*bounds(t)])
 parts[ref]=silhouette(t),bounds(t)[2],bounds(t)[5]
save('结构/全板实模.csv','器件 面 几何组 X1 Y1 Z1 X2 Y2 Z2',sorted(actual))
coll=[];mins=[]
for n,g,z,h in base:
 if n in ('J2','SPACER0','SPACER1'):continue
 if n=='KEY':
  g=sh.union_all([g,translate(g,-.30*math.cos(math.radians(f.a)),-.30*math.sin(math.radians(f.a))),translate(g,.04*math.cos(math.radians(f.a)),.04*math.sin(math.radians(f.a)))])
 if n=='WHEEL':g=f.sweep;z-=.15;h+=.30
 if n=='BATT_MAX':g=f.lim;z-=.10;h+=.10
 hits=[]
 for ref,j,t,b,u in T:
  if ref=='ENC1'and n=='DRIVE_HEX':continue
  dz=max(b-z-h,z-u);gap=g.distance(t)
  if dz<-1e-5 and gap<1e-6 and g.intersection(t).area>1e-6:
   coll.append([n,ref,j,round(g.intersection(t).area,6),round(-dz,6)])
  hits.append((math.hypot(gap,max(dz,0)),ref,j))
 mins.append([n,*min(hits)])
print('initial conflicts',coll[:10])
assert min(r[1]for r in mins)>0
assert parts['J5'][2]<1.86
assert min(r[1] for r in mins if r[0]=='TRAY')>.30
assert min(r[1] for r in mins if r[0]=='REAR_COVER')>.76

save('结构/零件近邻.csv','部件 最近距离 对象 实体索引',mins)
# PCB backside relative XY. B profile inferred by translating the identical upper socket mesh down to stock solder plane.
def channel(box,lo,hi,skip):
 hits=[];gaps=[]
 for k,(g,a,b)in parts.items():
  if k in skip:continue
  dz=max(lo-b,a-hi)
  if g.intersects(box):
   gaps.append([dz,k])
   if dz<0:hits.append(k)
 return sorted(hits),sorted(gaps)
card=sh.box(100.176,100.25,134.0,112.05)
# envelope covers a nominal 1mm card, slot offsets and vertical insertion excursion
stock=channel(card,-2.70,-1.25,['SD1'])
now=channel(card,-6.70,-5.25,['SD1'])
print('card stock',stock[0],'new',now[0],now[1][0]);save('结构/抽卡通道.csv','器件 旧Z有符号间隔 新Z有符号间隔',[[k,z,dict((k1,z1)for z1,k1 in now[1])[k]] for z,k in stock[1]])
print('cover',-6.70-(-7.45))
print('connector nearest',min((g.distance(parts['SD1'][0]),k)for k,(g,l,h)in parts.items() if k!='SD1'and fp[k][0]=='B'))
# Sliding against board only, rear housing and cable must be removed. 
assert not now[0] and 'J1' in stock[0] and now[1][0][0]>.8
assert len(p['SD1'])==3
tips=p['SD1'][0].reshape(-1,3)
matches=[]
for row in rows('结构/SD1接口.csv'):
 x,y,w,h=map(float,[row[k] for k in ('X','Y','端宽','端长')])
 pad=[v for v in d['pads']if v[0]=='SD1' and math.dist((x,y),v[4:6])<.0001][0]
 poly=geom(pad[9]);g=sh.box(x-h/2,y-w/2,x+h/2,y+w/2)
 assert poly.contains(g)
 for pt in list(g.exterior.coords)[:4]:
  for z in (-1,-5):assert np.min(np.linalg.norm(tips-(*pt,z),axis=1))<.0001
 matches.append([row['件'],row['脚'],pad[2],x,y,poly.boundary.distance(g)])
save('结构/SD1端子复验.csv','件 脚 网 X Y 名义盘边余',matches)
# keep body and plug gauges clear
usb=sh.box(118.926,108.15,135,118.95)
dock=f.j2.buffer(.2,join_style='mitre')
for name,g,a,b,ref in [('USB',usb,-4.7,-1.15,'J1'),('MAG',dock,-11,-5.48,'J2')]:
 assert not channel(g,a,b,[ref])[0],name
 for n,poly,z,h in base:
  if n in ('J2','SPACER0','SPACER1'):continue
  if z+h<=a or z>=b:continue
  if poly.intersection(g).area>1e-5:print('port collision',n);coll.append([name,n])
assert not coll,coll

# Endpoints and silhouettes for every other board-mounted part
for x,y in itertools.combinations(parts,2):
 if fp[x][0]!=fp[y][0]:continue
 g,a,b=parts[x];t,q,r=parts[y]
 if min(b,r)>max(a,q)+1e-5:assert g.intersection(t).area<1e-7,(x,y)
web=sh.MultiPoint(np.unique(np.vstack(p['PCB']).reshape(-1,3)[:,:2],axis=0))
print('max pcb radius',max(math.dist(f.origin,q.coords[0])for q in web.geoms))
for n,g,z,h in base:
 if z>=0 or z+h<=-1+1e-8:continue
 assert not g.intersects(web),(n,'pcb edge')
print('3D geometry groups',len(T),'body-pair check complete')
