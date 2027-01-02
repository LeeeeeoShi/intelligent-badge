"""Read a two-column time_us,usb_mA CSV from an already approved recording.
Time zero denotes attachment. No instrument connection. No pass/fail claim.
Use --self-test for deterministic synthetic cases. Python 3.10+, standard library.
"""
import csv,sys,math,json
from pathlib import Path
def split_regions(rows):
 regions=[];start=last=prev=None;q=whole=peak=0.;n=0;gapmax=0.
 def close():
  regions.append(dict(start_us=start,last_crossing_us=last,above_100mA_uC=q,during_overthreshold_uC=whole,peak_mA=peak))
 for t,i in rows:
  if not (math.isfinite(t) and math.isfinite(i)):raise ValueError("non-finite data")
  if prev is None:
   if t>0 or i>100:raise ValueError("need baseline at or before attachment")
   prev=(t,i);continue
  t0,i0=prev;prev=(t,i);dt=t-t0
  if dt<=0 or dt>1.0000001:raise ValueError("timestamps must increase at intervals <=1 us")
  n+=1;gapmax=max(gapmax,dt)
  if t<=0:continue
  if t0<0:
   i0+=(i-i0)*(-t0)/dt;t0=0.;dt=t
  if max(i0,i)<=100:continue
  left=t0 if i0>=100 else t0+dt*(100-i0)/(i-i0)
  right=t if i>=100 else t0+dt*(100-i0)/(i-i0)
  if start is not None and left-last>=100-1e-9:
   close();start=None
  if start is None:start=left;q=whole=peak=0.
  last=right;peak=max(peak,i0,i)
  area=(max(0.,i0-100)+max(0.,i-100))*(right-left)/2000
  q+=area;whole+=area+.1*(right-left)
 if start is not None:close()
 if not n or prev[0]<100000+(regions[0]['start_us'] if regions else 0):
  raise ValueError("capture too short for a full 100 ms after attach and first event")
 if start is not None and prev[0]-last<100:raise ValueError("last region may be truncated")
 return dict(max_step_us=gapmax,region_count=len(regions),max_above_100mA_uC=max((r['above_100mA_uC']for r in regions),default=0.),regions=regions)
def run_tests():
 def pulse(at):
  return split_regions((i,200 if i in at else 0) for i in range(-1,101001))
 assert pulse([])['region_count']==0
 q=pulse([100,200]);assert q['region_count']==1 and abs(q['max_above_100mA_uC']-.1)<1e-10
 q=pulse([100,201]);assert q['region_count']==2 and abs(q['max_above_100mA_uC']-.05)<1e-10
 assert abs(pulse(range(1,502))['max_above_100mA_uC']-50.05)<1e-9
 for bad in [[(0,1),(1,3)],[(0,0),(2,0)],[(0,0),(0,0)],[(0,0),(1,float('nan'))],[(1,0),(2,0)],[(0,120),(1,0)],((t,180 if t>90000 else 0)for t in range(100006))]:
  try:split_regions(bad)
  except ValueError:continue
  raise RuntimeError("bad input accepted")
 print("Synthetic tests only. 4 numerical cases and 7 invalid recordings checked.")
if __name__=='__main__':
 if sys.argv[1:]==['--self-test']:
  if not __debug__:raise ValueError('enable assertions')
  run_tests()
 elif len(sys.argv)==2:
  with Path(sys.argv[1]).open(encoding='utf-8-sig',newline='')as f:
   it=csv.reader(f)
   if next(it)!=['time_us','usb_mA']:raise ValueError("need time_us,usb_mA")
   print(json.dumps(split_regions((float(a),float(b))for a,b in it),indent=2,allow_nan=False))
 else:sys.exit('python3 trace_charge.py --self-test | file.csv')
