from mesh import *
def test(name,file):
 d=get(name);fp=d['fp'];p=loadmesh(file,fp)
 assert not [r for r,v in fp.items() if not v[-1]and r not in p]
 pins=[q for q in d['pads'] if q[0].startswith('TP')]
 holes=d['holes'];allprobes=[]
 for ref,_,net,_,x,y,w,h,angle,poly,pst in pins:
  part=[];tube=[];o=sh.Point(x,y)
  side=fp[ref][0]
  for k,groups in p.items():
   if k=='PCB'or fp[k][0]!=side:continue
   for f in groups:
    box=bounds(f)
    if x<box[0]-8 or x>box[3]+8 or y<box[1]-8 or y>box[4]+8:continue
    u=silhouette(f).distance(o)
    part.append((u,k))
    if (box[5]-1.0132 if side=='F'else -box[2]-.085)>3.50:tube.append((u,k))
  dist,part=min(part);st,near=min(tube,default=(99,'-'))
  gap,other=min((math.dist((x,y),u[4:6]),u[0])for u in pins if u[0]!=ref and fp[u[0]][0]==side)
  allprobes.append([ref,net,side,x,y,w/2-.4,dist-.4,part,st-.9 if near!='-'else '',near,gap-1.8,other])
 print(name,'n',len(pins),'min',[(col,min((r[col],r[0])for r in allprobes if r[col]!=''))for col in [5,6,10]],[(q[0],round(q[8],2),q[9])for q in allprobes if q[8]!='' and q[8]<.8])
 assert all(min(t[5],t[6],t[10])>0 and (not t[8] or t[8]>0)for t in allprobes)
 save('审查/'+name+'/治具净空.csv','针 网络 面 X Y 盘边余 针至实体 最近器件 筒至高件 高件 筒间余 邻针',allprobes)
for name,file in [('Pro21_c50','c.glb'),('Link51','l.glb')]:test(name,file)
