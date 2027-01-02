"""Python 3.10+ and openpyxl. Supply D01 repository directory and optionally internal WKB directory with Shapely 2."""
import csv,hashlib,math,sys,subprocess,tempfile
from pathlib import Path
if not __debug__:raise RuntimeError('Assertions required')
R=Path(__file__).resolve().parent
D=Path(sys.argv[1]).resolve()
def rows(f):
 with f.open(encoding='utf-8-sig',newline='')as g:return list(csv.reader(g))
def check(base,src):
 out=set()
 for line in src.read_text(encoding='utf-8').splitlines():
  h,k=line.split('  ',1);p=(base/k).resolve()
  assert base in p.parents and k not in out and hashlib.sha256(p.read_bytes()).hexdigest()==h,k
  out.add(k)
 return out
def same(a,b):
 if a==b:return True
 try:return math.isclose(float(a),float(b),abs_tol=1.e-7,rel_tol=1.e-9)
 except ValueError:return False
def run(cmd,*args):
 r=subprocess.run([sys.executable,str(R/cmd),*map(str,args)],stdout=subprocess.PIPE)
 if r.returncode:print(r.stdout.decode());r.check_returncode()
 print('ran',cmd,flush=True)
our=check(R,R/'SHA256SUMS')
check(D,R/'D01_INPUTS.sha256')
base=check(D,D/'SHA256SUMS')
assert len(base)==220
todo=rows(R/'30项全板检查.csv')[1:];orig=rows(D/'19_最终验收/AI16B_30项阶段检查.csv')[1:]
assert len(todo)==len(orig)==30
for a,b in zip(todo,orig):assert a[:3]==b[:3] and a[5]==b[4] and a[5] in base and a[7] in our and not any(a[8:])
hist=rows(D/'21_问题与整改/AI16B_历史15项.csv')[1:]
tests=rows(D/'20_实物验证计划/AI16B_33项试验卡.csv')[1:]
assert len(hist)==15 and all(x[4]=='未关闭'for x in hist)
assert len(tests)==33 and all(x[16]=='未执行'and not any(x[14:16])for x in tests)
idx=rows(R/'整板核对/05_原始清单核对.csv')[1:]
guide=rows(next(D.glob('专项复核/清单/*14表原始键*csv')))[1:]
assert len(guide)==14 and len(idx)==16 and sum(int(r[1]) for r in idx)==6100
for a,b in zip(idx,guide):assert a[:2]==b[:2] and a[2]==b[5] and a[4]==b[6]
for i,k in [(14,'*第一本1340*csv'),(15,'AI16B*623*csv')]:
 t=rows(next((D/'专项复核/清单').glob(k)))[1:]
 assert len(t)==len({v[0]for v in t})==int(idx[i][1])==int(idx[i][2])
print('D01 checksums, 30 stages, 15 open, 33 untested. Index counts only for private originals.',flush=True)
with tempfile.TemporaryDirectory()as tmp:
 p=Path(tmp)
 run('整板核对/audit.py',D/'R5-AI16B-review-HOLD.zip',p/'整板核对')
 run('数字接口/check.py',D,p/'数字接口')
 run('能量路径/energy.py',D,p/'能量路径')
 run('两板互连/interface.py',p/'整板核对',D,p/'两板互连')
 if len(sys.argv)>2:
  for script in ['verify_cam','return_paths']:run('制造复审/'+script+'.py',D,Path(sys.argv[2]).resolve(),p/'制造复审')
 else:print('NO WKB: hash check only on 8 CAM tables')
 expected={k for k in our if k.endswith('.csv') and '/' in k and not k.startswith('整板核对/05_') and (len(sys.argv)>2 or not k.startswith('制造复审/'))}
 assert {str(f.relative_to(p))for f in p.rglob('*.csv')}==expected
 total=0
 for k in sorted(expected):
  a,b=rows(p/k),rows(R/k);assert len(a)==len(b),k
  for i,(x,y) in enumerate(zip(a,b),1):
   assert len(x)==len(y) and all(same(s,t) for s,t in zip(x,y)),(k,i)
  total+=len(a)-1
 print('PASS D03',len(expected),'tables recomputed',total,'rows. HOLD. No physical tests.')
