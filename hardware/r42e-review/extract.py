import wx
app=wx.App(False)
import pcbnew as p,os,json,math,hashlib,pathlib
from pathlib import Path

def mm(v):return p.ToMM(v)
def pts(c):return [mm(c.CPoint(i))for i in range(c.PointCount())]
def pg(poly):return [[pts(poly.COutline(i)),[pts(poly.CHole(i,h)) for h in range(poly.HoleCount(i))]]for i in range(poly.OutlineCount())]
def extract(src,name):
 b=p.LoadBoard(str(src));ll=[p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.In5_Cu,p.In6_Cu,p.B_Cu] if b.GetCopperLayerCount()==8 else [p.F_Cu,p.B_Cu]
 d={'hash':hashlib.sha256(src.read_bytes()).hexdigest(),'fp':{},'pads':[],'tracks':{},'vias':{},'holes':[],'dots':[],'fills':[],'ko':[],'edge':[]}
 for f in b.GetFootprints():
  ref=f.GetReference();side='B' if f.IsFlipped()else 'F'
  assert ref not in d['fp']
  d['fp'][ref]=[side,*mm(f.GetPosition()),f.GetOrientationDegrees(),str(f.GetFPID().GetLibItemName()),f.GetValue(),f.IsExcludedFromPosFiles()]
  for a in f.Pads():
   num=a.GetNumber();net=a.GetNetname();x,y=mm(a.GetPosition());dr=mm(a.GetDrillSize())
   if dr[0]>0:
    assert dr[0]==dr[1]
    d['holes'].append([x,y,dr[0],ref+'.'+num,'NPTH'if a.GetAttribute()==p.PAD_ATTRIB_NPTH else 'PTH'])
   for i,l in enumerate(ll):
    if a.IsOnLayer(l):
     shape=p.SHAPE_POLY_SET();a.TransformShapeToPolygon(shape,l,0,100,p.ERROR_INSIDE)
     d['pads'].append([ref,num,net,i,x,y,*mm(a.GetSize()),a.GetOrientationDegrees(),pg(shape),a.IsOnLayer(p.F_Paste) or a.IsOnLayer(p.B_Paste)])
  for z in f.Zones():
   if z.GetIsRuleArea():d['ko'].append([ref,z.GetZoneName(),pg(z.Outline()),[b.GetLayerName(l) for l in z.GetLayerSet().Seq()]])
 for a in b.GetTracks():
  u=a.m_Uuid.AsString();n=a.GetNetname()
  if isinstance(a,p.PCB_VIA):
   x,y=mm(a.GetPosition());dia=a.GetDrillValue()/1e6;d['vias'][u]=[n,x,y,a.GetWidth(p.F_Cu)/1e6,dia];d['holes'].append([x,y,dia,u,'VIA'])
  else:d['tracks'][u]=[n,ll.index(a.GetLayer()),*mm(a.GetStart()),*mm(a.GetEnd()),a.GetWidth()/1e6]
 for z in b.Zones():
  if not z.GetIsRuleArea():
   for i,l in enumerate(ll):
    if z.IsOnLayer(l):d['fills'].append([i,z.GetNetname(),pg(z.GetFilledPolysList(l))])
 for s in list(b.GetDrawings())+[g for f in b.GetFootprints() for g in f.GraphicalItems()]:
  if not hasattr(s,'GetShapeStr'):continue
  ty=s.GetShapeStr()
  if s.GetLayer() in (p.F_SilkS,p.B_SilkS) and ty=='Circle':d['dots'].append(['F' if s.GetLayer()==p.F_SilkS else 'B',*mm(s.GetCenter())])
  if s.GetLayer()==p.Edge_Cuts:d['edge'].append([ty,mm(s.GetStart()),mm(s.GetEnd()),mm(s.GetArcMid()) if ty=='Arc' else mm(s.GetCenter()) if ty=='Circle' else None])
 Path('审查/'+name+'.json').write_text(json.dumps(d,separators=(',',':')))
 print(name,d['hash'][:8],len(d['fp']),len(d['tracks']),len(d['holes']),len(d['dots']))
for n in ['Pro21_c50','Link51']:extract(Path('工程')/n/(n+'.kicad_pcb'),n)
