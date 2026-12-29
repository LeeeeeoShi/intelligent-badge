exec(open('geometry.py').read().split('path=P(')[0])
print('rotated arc centers',[(round(x,4),round(y,4),round(r,4))for (x,y),r in [(rotate(sh.Point(*xy),-74,origin=d['fp']['ENC1'][1:3]).coords[0],r)for xy,r in arcs[1:]]])
for n in ['Pro21_c50','Link51']:
 z=get(n);groups=[[]for _ in range(8 if n=='Pro21_c50'else 2)]
 for k,(net,i,x,y,u,v,w)in z['tracks'].items():groups[i].append([k,net,sh.LineString([(x,y),(u,v)]),w/2])
 for k,(net,x,y,w,h)in z['vias'].items():
  for a in groups:a.append([k,net,sh.Point(x,y),w/2])
 for r,p,net,l,x,y,w,h,rot,g,pst in z['pads']:
  if g and not any(key.startswith(r+'.') and tag=='NPTH' for xx,yy,sz,key,tag in z['holes'] if abs(xx-x)+abs(yy-y)<1e-6):groups[l].append([r+'.'+p,net,geom(g),0])
 for idx,(l,net,poly)in enumerate(z['fills']):
  if poly:groups[l].append(['fill'+str(idx),net,geom(poly),0])
 a=[]
 for l,v in enumerate(groups):
  arr=[q[2]for q in v];t=sh.STRtree(arr);maxr=max(q[3] for q in v)
  for i,(k,m,g,r) in enumerate(v):
   for j in t.query(g,predicate='dwithin',distance=.26+maxr+r):
    key,net,h,w=v[j]
    if j<=i or m==net:continue
    gap=g.distance(h)-w-r
    if gap<=.25:a.append([gap,l,k,m,key,net])
 a.sort()
 print(n,'closest',a[:1],sum(q[0]<.11999 for q in a))
 save('审查/'+n+'/含铺铜净距.csv','净距 层 位号一 网络一 位号二 网络二',a)
 if n=='Pro21_c50':
  for name,m in [('outer',outer),('slot',slot)]:
   print(name,min((g.distance(m)-r,k,l,net)for l,v in enumerate(groups)for k,net,g,r in v))
  print('enc npth',[(min((g.distance(sh.Point(x,y))-w/2-r,k,l)for l,v in enumerate(groups)for k,net,g,r in v),sh.Point(x,y).distance(slot)-w/2)for x,y,w,key,tag in z['holes']if key=='ENC1.'])
