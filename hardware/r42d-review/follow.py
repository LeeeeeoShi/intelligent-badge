exec(open('extract.py').read().split('for n in [')[0])

b=p.LoadBoard('工程/Pro21_c50/Pro21_c50.kicad_pcb')
import csv
with open('结构/开盖.csv','w',encoding='utf-8-sig') as o:
 c=csv.writer(o);c.writerow(['位号','左','上','右','下'])
 for f in b.GetFootprints():
  if f.IsFlipped():continue
  q=f.GetCourtyard(p.F_CrtYd)
  z=q.BBox() if q.OutlineCount() else f.GetBoundingBox(False,False)
  c.writerow([f.GetReference(),*mm(z.GetOrigin()),*mm(z.GetEnd())])
