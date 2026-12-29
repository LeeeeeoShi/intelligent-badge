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
assert min(r[1] for r in mins if r[0] in ('REAR_COVER','REAR_LEDGE','HATCH','HATCH_INNER','HATCH_PSA'))>.76

save('结构/零件近邻.csv','部件 最近距离 对象 实体索引',mins)
# Back side. Z referenced to front surface.
def channel(box,lo,hi,skip):
 hits=[];gaps=[]
 for k,(g,a,b)in parts.items():
  if k in skip:continue
  dz=max(lo-b,a-hi)
  if g.intersects(box):
   gaps.append([dz,k])
   if dz<0:hits.append(k)
 return sorted(hits),sorted(gaps)
# Amphenol drawing GTFH081X1YHR CX1, component side. Back side Y reflected.
assert fp['SD1'][0]=='B' and fp['SD1'][3]==0
assert math.dist(fp['SD1'][1:3],(91.51,105.59))<.00001
pads=[v for v in d['pads']if v[0]=='SD1'];assert len(pads)==12
matches=[]
for q in rows('结构/SD1接口.csv'):
 x,y,w,h=[float(q[k])for k in ('X','Y','盘宽','盘长')]
 a,=[v for v in pads if math.dist((x,y),v[4:6])<.00001]
 assert list(a[1:4])==[q['脚'],q['网'],7] and a[-1]
 assert geom(a[9]).symmetric_difference(sh.box(x-w/2,y-h/2,x+w/2,y+h/2)).area<1e-6
 matches.append([a[1],a[2],*a[4:8],True])
save('结构/SD1端子复验.csv','脚 网 X Y 宽 长 对图一致',matches)
# Service with rear cover removed. Vertical access plus conservative closed-to-upright travel.
# The projected union for 0..90 degrees includes the slide and 15 mm service envelope.
x,y=fp['SD1'][1:3];X=x;Y=y+7.9
assert abs(parts['SD1'][1]+2.83)<.001
assert parts['SD1'][0].bounds[1]<y-7.09
travel=[]
for deg in range(91):
 t=math.radians(deg)
 # Overbound the moving lid around a hinge near the south edge, plus lateral allowance.
 reach=15*math.cos(t)+1.83*math.sin(t)
 lo=Y-max(reach,15)-.20;hi=Y+.50
 g=sh.box(X-7.50,lo,X+7.50,hi)
 # cover removed, all rear devices including J2
 near=min((g.distance(v),k) for k,(v,a,b)in parts.items()if k!='SD1'and fp[k][0]=='B')
 assert near[0]>0,(deg,near)
 for n,v,z,h in base:
  if n.startswith('HATCH') or z>=-1:continue
  assert v.distance(g)>0,(deg,n)
 assert f.opening.contains(g)
 travel.append([deg,lo,hi,round(near[0],6),near[1],g.distance(f.opening.boundary)])
save('结构/抽卡通道.csv','角度 最小Y 最大Y 最小XY间距 位号 至舱边',travel)
print('service clearance',min(q[3] for q in travel))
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
