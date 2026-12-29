from production import *
cam=[];tests=[]
for n in ('Pro21_c50','Link51'):
 b=P('审查')/n;d=get(n);ap=[];cnt=collections.Counter()
 for s,suf in [('F','gtp'),('B','gbp')]:
  for ref,p in paste(next(b.glob('*.'+suf))):
   g=sh.affinity.scale(p,1,-1,origin=(0,0))
   sig=(s,sh.normalize(g).wkb)
   cnt[sig]+=1
   if cnt[sig]==1:ap.append((s,ref,g,sig))
 result=[];bridges=[]
 for i,(s,r,g,sig) in enumerate(ap):
  gap,j=min((g.distance(h),j)for j,(t,k,h,f)in enumerate(ap)if t==s and j!=i)
  other=min(g.distance(h)for t,k,h,f in ap if s==t and k!=r)
  if gap<.100001:bridges.append((i,j,gap,r,ap[j][1]))
  er=g.buffer(-.005,join_style='mitre')
  row=[i,s,r,*g.centroid.coords[0],cnt[sig],j,gap,other,g.area,g.length,g.area/g.length/.66,*[g.area/g.length/t for t in [.1,.08,.075]],er.area/er.length/.08,er.area/er.length/.66,g.area*.08,g.area*.08*.7,g.area*.08*1.2]
  result.append(row)
  if r in ['J5','U7','U31','U29','C107','C50','J1']and n=='Pro21_c50':tests.append(row+['','','',''])
 keys='ID 面 位号 X Y 重数 邻ID 净桥 他件窗距 面积 周长 tmax066 AR100 AR080 AR075 缩边5um_AR080 缩边5um_tmax066 V080 TE70体积 TE120体积'
 save(b/'唯一窗.csv',keys,result);print(n,len(result),collections.Counter(q[2]for q in result if q[5]>1),min(q[7]for q in result),bridges[:6])
 for r in ['J5','U7','U31','U29','C107','C50','J1','*']:
  rr=[q for q in result if q[2]==r or r=='*']
  if rr:print(r,len(rr),'bridge other AR100 AR080 tmaxEr',*[round(min(q[k]for q in rr),6)for k in [7,8,12,13,16]])
 for r,num,net,l,x,y,w,h,ang,poly,pst in d['pads']:
  if n!='Pro21_c50' or (r,num) not in [('C107','1'),('C50','1'),('U29','3'),('R103','1'),('R96','1') ]or l not in (0,7): continue
  for s,k,g,_ in ap:
   if k==r and (l==0)==(s=='F') and g.intersects(geom(poly)):
    gap,key=min((g.distance(sh.Point(round(u,3),round(v,3)))-z/2,key)for u,v,z,key,typ in d['holes'])
    print(k,num,s,gap,key);cam.append([r,num,s,*g.centroid.coords[0],gap,key,gap-.05-.025,gap-.025-.01-.01])
 print('hole',collections.Counter((t,r)for x,y,r,k,t in d['holes']))
save('审查/邻孔情景.csv','位号 脚 面 X Y 孔净距 孔 偏50涨25 偏25涨10切10',cam)
save('审查/SPI待测.csv',keys+' SPI体积 SPI偏位 转移率 结论',tests)
# Board boxes from pcbnew. No inference of lever pivot.
box=sh.box(90.643842,116.755706,101.793842,120.555706)
for q in rows('结构/开盖.csv'):
 r,*bounds=q.values();g=sh.box(*map(float,bounds))
 if r!='J5'and g.distance(box)<.65: print('lid',r,round(g.distance(box),6),g.bounds)
