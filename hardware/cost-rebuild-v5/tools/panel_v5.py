"""Run from staging containing badge/ and badge-dock/ using KiCad 10 + KiKit 1.8.1."""
import wx,pcbnew as p,math,shutil,json,tempfile,hashlib
from pathlib import Path
from shapely.geometry import box,LineString
from kikit.panelize import Panel,Origin
app=wx.GetApp() or wx.App(False);wx.Log.EnableLogging(False)
mm=p.FromMM
out=Path('panel-rebuilt').resolve();out.mkdir(exist_ok=True)
pcb=out/'panel.kicad_pcb';source=Path('mainboard/work.kicad_pcb').resolve()
panel=Panel(str(pcb));main=p.LoadBoard(str(source))
panel.inheritDesignSettings(main);panel.inheritLayerNames(main)
data={};libs=[];expected={}
with tempfile.TemporaryDirectory() as tmp:
 for src,n,prefix,x,y in [('mainboard','BadgeParts','MAIN_',73.6,73.6),('dock','DockParts','DOCK_',84,128.4)]:
  d=Path(src);path=d/'work.kicad_pcb';b=p.LoadBoard(str(path.resolve()));stage=Path(tmp)/src;stage.mkdir()
  assert b.GetCopperLayerCount()==4 and b.GetDesignSettings().GetBoardThickness()==mm(1)
  for fp in b.GetFootprints():
   expected[('' if src=='mainboard' else 'D_')+fp.GetReference()]=sorted((pad.GetNumber(),(prefix+pad.GetNetname()) if pad.GetNetname() else '')for pad in fp.Pads())
  data[src]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'footprints':len(list(b.GetFootprints()))}
  shutil.copytree(d/'BoardParts.pretty',out/(n+'.pretty'),dirs_exist_ok=True)
  libs.append('(lib (name "'+n+'") (type "KiCad") (uri "${KIPRJMOD}/'+n+'.pretty") (options "") (descr ""))')
  st=stage/path.name;st.write_text(path.read_text().replace('(footprint "BoardParts:', '(footprint "'+n+':'))
  shutil.copyfile(d/'work.kicad_pro',stage/'work.kicad_pro')
  panel.appendBoard(st,p.VECTOR2I(mm(x),mm(y)),origin=Origin.TopLeft,tolerance=mm(15),netRenamer=lambda i,r:prefix+r,refRenamer=lambda i,r:r if src=='mainboard' else 'D_'+r,inheritDrc=False)
(out/'fp-lib-table').write_text('(fp_lib_table (version 7)\n'+'\n'.join(libs)+')\n')
m,d=[g.substrates for g in panel.substrates]
print(m.bounds,d.bounds,flush=True)
base=d.bounds[1];cent=(m.bounds[1]+m.bounds[3])/2
holes=[]
for xc in [89.5,110.5]:
 left,right=mm(xc-3),mm(xc+3)
 # Clip only lower portion of the original contour. Drill at arc length intervals.
 arc=m.boundary.intersection(box(left,mm(119),right,base))
 assert arc.geom_type=='LineString',arc.geom_type
 panel.boardSubstrate.union(box(left,mm(119),right,base+mm(.3)))
 for ln in [arc,LineString([(left,base),(right,base)])]:
  for k in range(-2,3):
   pt=ln.interpolate(ln.length/2+k*mm(1.04))
   pos=p.VECTOR2I(round(pt.x),round(pt.y));holes.append(p.ToMM(pos))
   panel.addNPTHole(pos,mm(.6),ref='MB'+str(len(holes)),excludedFromPos=True)
panel.save(reconstructArcs=True,refillAllZones=True)
shutil.copyfile(source.with_suffix('.kicad_pro'),pcb.with_suffix('.kicad_pro'))
b=p.LoadBoard(str(pcb));actual={fp.GetReference():sorted((d.GetNumber(),d.GetNetname())for d in fp.Pads())for fp in b.GetFootprints() if not fp.GetReference().startswith('MB')}
bad=[(r,expected.get(r),actual.get(r))for r in set(expected)|set(actual)if expected.get(r)!=actual.get(r)]
assert not bad,(len(bad),str(bad[:1])[:220])
assert len(list(b.GetFootprints()))==len(expected)+20
assert b.GetCopperLayerCount()==4 and b.GetDesignSettings().GetBoardThickness()==mm(1)
data.update(holes_mm=holes,hole_diameter_mm=.6,pitch_mm=1.04,pad_net_differences=len(bad),footprints=len(expected),layers=4,thickness=1,release=False)
(out/'source-check.json').write_text(json.dumps(data,indent=2)+'\n')
print('matched',len(expected),len(holes))
