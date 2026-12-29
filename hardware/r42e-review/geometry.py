from production import *
import numpy as np
from math import pi,hypot,atan2,cos,sin,acos,degrees
d=get('Pro21_c50')
def arc(a,b,m):
 a,b,m=map(np.array,(a,b,m));o=np.linalg.solve([2*(a-m),2*(b-m)],[a@a-m@m,b@b-m@m]);r=np.linalg.norm(m-o)
 s,e,i=[atan2(*(q-o)[::-1]) for q in (a,b,m)];angle=(e-s)%(2*pi)
 if (i-s)%(2*pi)>angle:angle-=2*pi
 q=np.linspace(s,s+angle,1+max(32,int(abs(angle)*1000)));q=o+r*np.c_[np.cos(q),np.sin(q)];q[0],q[-1]=a,b;return sh.LineString(q),o,r
def bounds(pg):return [round(q,6)for q in pg.bounds]
edge=[];arcs=[]
for ty,a,b,m in d['edge']:
 if ty=='Line':g=sh.LineString([a,b])
 else:
  g,o,r=arc(a,b,m);arcs.append((o,r))
  if r>10:origin=o
 edge.append(g)
outline=sh.line_merge(sh.MultiLineString(edge));loops=sorted(outline.geoms,key=lambda q:q.length,reverse=True)
print('loops',[(p.is_ring,bounds(p))for p in loops],'arc radii',[round(a[1],6)for a in arcs])
outer,slot=loops;print('slot-edge',outer.distance(slot))
ko=next(geom(g)for ref,n,g,ll in d['ko'] if ref=='U1')
path=P('审查');f=path/'分板量测_HOLD.dxf';text=f.read_text()
s=text.split('2\nENTITIES\n')[1].split('0\nENDSEC')[0].strip().splitlines();ent=[]
for k,v in zip(s[::2],s[1::2]):
 if k=='0':ent.append({})
 ent[-1][k]=v
def xy(q,i='10',j='20'):return float(q[i])+61.68,138-float(q[j])
def line(q):
 a,b=xy(q)
 if q['0']=='LINE':return sh.LineString([(a,b),xy(q,'11','21')])
 assert q['0']=='ARC'
 u,v=map(lambda k:math.radians(float(q[k])),['50','51']);r=float(q['40']);theta=(v-u)%(2*pi);w=np.linspace(u,u+theta,1+max(24,int(theta*1500)));return sh.LineString(np.c_[a+r*np.cos(w),b-r*np.sin(w)])
def layer(k):return sh.union_all([line(q)for q in ent if q.get('8')==k])
assert set(q['1']for q in ent if q['8'].startswith('FP_ID_'))==set(d['fp'])
print('dist edge',outer.hausdorff_distance(layer('PCB_EDGE')),slot.hausdorff_distance(layer('ENC_SLOT')))
print('KO',ko.intersection(outer).length,ko.distance(layer('WIN2_CL'))-.5,ko.intersection(layer('WIN2_CL').buffer(.5)).area)
solids=[[]for i in range(8)]
for k,(n,i,x,y,u,v,w) in d['tracks'].items():solids[i].append([k,n,sh.LineString([(x,y),(u,v)]),w*.5])
for k,(n,x,y,w,h)in d['vias'].items():
 for group in solids:group.append([k,n,sh.Point(x,y),w*.5])
for k,p,n,l,x,y,w,h,rot,gs,paste in d['pads']:
 if n:solids[l].append([k+'.'+p,n,geom(gs),0])
gaps=[];paths=[];rf=[];nearest=[];combo=[]
for i,objects in enumerate(solids):
 arr=[o[2]for o in objects];tree=sh.STRtree(arr);maxrad=max(o[-1] for o in objects)
 for j,(k,n,g,r)in enumerate(objects):
  for a in tree.query(g,predicate='dwithin',distance=.18+r+maxrad):
   h,m,q,s=objects[a]
   if a<=j or m==n:continue
   gap=g.distance(q)-r-s
   if gap<=.16:gaps.append([gap,i,k,n,h,m])
 zones=[[f'zone{j}',n,geom(pol),0]for j,(ly,n,pol)in enumerate(d['fills'])if ly==i]
 copper=sh.union_all([g if r==0 else g.buffer(r,quad_segs=48) for k,n,g,r in objects+zones])
 combo.append(copper)
 rf.append([i,ko.intersection(copper).area,ko.distance(copper),ko.buffer(15,quad_segs=96).intersection(copper).area])
 for k in ['WIN1_CL','WIN2_CL','WIN3_CL','WIN4_CL','TRIM_CL']:
  tool=layer(k)
  gap,ref,net=min((tool.distance(g)-r-.5,h,n)for h,n,g,r in objects+zones)
  paths.append([k,i,gap,ref,net,tool.distance(ko)-.50])
 for k in ('R96.1','R103.1','C50.1','C4.1'):
  for h,n,g,r in objects:
   if h==k:nearest.append([k,*min((g.distance(q)-r-s,v,m) for v,m,q,s in objects if m!=n)])
print('min gap',sorted(gaps)[:2],'below',sum(v[0]<.119999 for v in gaps))
print('R',nearest);print('RF',rf);print('path',min(paths,key=lambda v:v[2]))
save('审查/铜间距.csv','mm 层 A 网络1 B 网络2',sorted(gaps))
save('审查/天线.csv','层 框内铜面积 净距 15mm扩区铜面积',rf)
save('审查/分板.csv','轨迹 层 最小铜距 对象 网络 到天线框',paths)
save('审查/关键间距.csv','位号 净距 最近异网对象 网络',nearest)
save('审查/边界弧.csv','中心X 中心Y R',[[*o,r]for o,r in arcs])
pins=rows(path/'裸板夹点.csv');sp=[]
for p in pins:
 x,y,r=map(float,[p['X'],p['Y'],p['直径']]);q=sh.Point(x,y);sp.append([p['ID'],x,y,r,q.distance(ko)-r/2,min(q.distance(layer(k))for k in ['WIN1_CL','WIN2_CL','WIN3_CL','WIN4_CL','TRIM_CL'])-r/2-.5,outer.distance(q)-r/2])
save('审查/裸板夹点.csv','ID X Y 直径 到禁区 到刀具 到板边',sp)

assert slot.distance(outer)>.80 and outer.intersection(ko).length==0
assert layer('WIN2_CL').distance(ko)-.5>.49
assert outer.hausdorff_distance(layer('PCB_EDGE'))<.00001 and slot.hausdorff_distance(layer('ENC_SLOT'))<.00001
assert min(x[2]for x in paths)>.300 and max(x[1]for x in rf)<1e-8
