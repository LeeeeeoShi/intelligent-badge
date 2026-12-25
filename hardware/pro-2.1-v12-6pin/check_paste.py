"""Check library and board paste dimensions and compare with drawing, millimetres."""
from pathlib import Path
import re,sys,csv
folder=Path(sys.argv[1])
part='FG-FPC0509-18RL-TAG'
lib=(folder/'BoardParts.pretty'/(part+'.kicad_mod')).read_text()
fp=(folder/'Pro21_c50.kicad_pcb').read_text().split('(footprint "BoardParts:'+part+'"')[1].split('\n\t)')[0]
def rects(s):
 result=[]
 for r in s.split('(fp_rect')[1:]:
  r=r.split('(layer "',1)
  if len(r)!=2 or not r[1].startswith('F.Paste"'):continue
  xy=re.findall(r'\((?:start|end) ([-\d.]+) ([-\d.]+)\)',r[0])
  ((x,y),(u,v))=[tuple(map(float,q)) for q in xy]
  result.append(tuple(round(f,5) for f in ((x+u)/2,(y+v)/2,abs(x-u),abs(y-v))))
 assert len(result)==20,len(result)
 assert not re.search(r'\(layers [^)]*"F.Paste"',s)
 return sorted(result)
assert rects(lib)==rects(fp)
items=rects(fp)
for i,(x,y,w,h) in enumerate(items):
 mp=i in [0,19]
 target=(-5.195 if i==0 else 5.195) if mp else (i-1)*.5-4.25
 assert x==target and y==(.65 if mp else -1.85) and w==.15 and h==.4,(i,x,y,w,h)
print('PASS: board/library paste 20 same; provisional, not validated')
