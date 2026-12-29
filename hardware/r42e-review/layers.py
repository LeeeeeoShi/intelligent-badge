import wx
app=wx.App(False)
import pcbnew as p,os,csv
from pathlib import Path
def norm(fp):
 if fp.IsFlipped():fp.Flip(fp.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
 fp.SetOrientationDegrees(0);fp.SetPosition(p.VECTOR2I(0,0))
 a=[]
 for z in fp.Pads():
  pt=z.GetPosition();w=z.GetSize();h=z.GetDrillSize();mask=tuple(z.IsOnLayer(i) for i in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.In5_Cu,p.In6_Cu,p.B_Cu,p.F_Mask,p.B_Mask,p.F_Paste,p.B_Paste])
  a.append((z.GetNumber(),round(pt.x/100)*100,round(pt.y/100)*100,w.x,w.y,h.x,h.y,int(z.GetShape()),mask,round(z.GetOrientationDegrees()%180,4),str(z.GetLocalSolderPasteMargin())))
 return sorted(a)
with open('审查/板库实层.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['工程','位号','封装','板盘','库盘','一致','首异'])
 for n in ['Pro21_c50','Link51']:
  d=Path('工程')/n;b=p.LoadBoard(str(d/(n+'.kicad_pcb')))
  for a in b.GetFootprints():
   pkg=str(a.GetFPID().GetLibItemName());lib=p.FootprintLoad(str((d/'BoardParts.pretty').resolve()),pkg)
   x=norm(a);y=norm(lib) if lib else []
   w.writerow([n,a.GetReference(),pkg,len(x),len(y),x==y,[(u,v)for u,v in zip(x,y)if u!=v][:1]])
