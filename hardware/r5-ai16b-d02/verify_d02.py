"""Verify D02 and use an empty temporary working copy for recalculations."""
from pathlib import Path
import sys,hashlib,tempfile,csv,subprocess,math,shutil
D=Path(__file__).resolve().parent
def need(ok,label):
 if not ok:raise ValueError(label)
def rows(f):
 with f.open(encoding='utf-8-sig',newline='')as q:return list(csv.reader(q))
def check(root,listing):
 names=set()
 for line in listing.read_text(encoding='utf-8').splitlines():
  h,k=line.split('  ',1);f=(root/k).resolve()
  need(root in f.parents and k not in names and hashlib.sha256(f.read_bytes()).hexdigest()==h,k)
  names.add(k)
 return names
def same(a,b):
 if a==b:return True
 try:return math.isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-7)
 except ValueError:return False
def run():
 src=Path(sys.argv[1]).resolve()
 items=check(D,D/'SHA256SUMS')
 inputs=check(src,D/'D01_INPUTS.sha256')
 print('inputs',len(inputs),'outputs',len(items),flush=True)
 orig=rows(src/'19_最终验收/AI16B_30项阶段检查.csv')[1:]
 todo=rows(D/'未完项与复验入口.csv')[1:]
 need(len(orig)==len(todo)==30,'stages')
 for v,r in zip(orig,todo):
  need(v[:3]==r[:3]and v[4]==r[4] and (src/r[4]).is_file() and (not r[5] or r[5]in items),v[0])
 with tempfile.TemporaryDirectory()as tmp:
  p=Path(tmp)
  for f in D.rglob('*.py'):
   k=f.relative_to(D);need(str(k)in items,str(k))
   t=p/k;t.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(f,t)
  for script,args in [('启动/trace_charge.py',['--self-test']),('启动/recheck.py',[src]),('准入/u24_review.py',[src]),('挂起/suspend_recheck.py',[src,p/'挂起']),('joint.py',[])]:
   z=subprocess.run([sys.executable,str(p/script),*map(str,args)],cwd=p,stdout=subprocess.PIPE,check=True)
   print('ran',script,flush=True)
  files={str(f.relative_to(p)) for f in p.rglob('*.csv')}
  need(files=={i for i in items if i.endswith('.csv')and i!='未完项与复验入口.csv'},'table set')
  count=0
  for k in files:
   expected=rows(D/k);actual=rows(p/k)
   need(len(expected)==len(actual),k)
   for i,(r,t)in enumerate(zip(expected,actual),1):
    need(len(r)==len(t)and all(same(u,v)for u,v in zip(r,t)),(k,i))
   count+=len(actual)-1
  print('PASS',len(files),'tables',count,'data rows, 30 stages. HOLD. No physical measurements.')
if __name__=='__main__':run()
