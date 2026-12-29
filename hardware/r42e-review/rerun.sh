#!/bin/bash
set -eu
cd "$(dirname "$0")"
export KC="${KC:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}"
export KP="${KP:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3}"
export EV="$(mktemp -d)"
echo "Isolated review: $EV"
cp -R 工程 "$EV/"
cp *.py "$EV/"
mkdir -p "$EV/结构" "$EV/审查" "$EV/追溯"
cp baseline.json "$EV/"
cp 审查/{58路孔壁.csv,供电边界.csv,全部回流.csv,分板量测_HOLD.dxf,裸板夹点.csv} "$EV/审查/"
cp 结构/SD1接口.csv "$EV/结构/"
cp 审查/D回流差异.csv "$EV/审查/D回流差异.csv"
cd "$EV"
set -eu
export TMPDIR="$EV/temp/"
mkdir -p "$TMPDIR"
"$KC" version
for b in Pro21_c50 Link51; do
 f="工程/$b/$b"
 mkdir -p "审查/$b"
 d=审查/$b
 shasum -a 256 "$f.kicad_pcb" "$f.kicad_pro" "$f.kicad_sch"
 "$KC" sch erc --severity-all --format json -o "$d/erc.json" "$f.kicad_sch"
 for state in input refill saved; do
  set --
  if [ "$state" = refill ];then set -- --refill-zones --save-board;fi
  "$KC" pcb drc --all-track-errors --severity-all --schematic-parity "$@" --format json -o "$d/$state.json" "$f.kicad_pcb"
 done
 shasum -a 256 "$f.kicad_pcb" "$f.kicad_pro" "$f.kicad_sch"
 "$KC" sch export netlist --format kicadxml -o "$d/nets.xml" "$f.kicad_sch"
 "$KC" pcb export pos --side both --format csv --units mm -o "$d/位置.csv" "$f.kicad_pcb"
 "$KC" pcb export drill --format excellon --excellon-units mm --excellon-zeros-format decimal -o "$d/" "$f.kicad_pcb"
 "$KC" pcb export gerbers -o "$d/" --layers F.Paste,B.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts "$f.kicad_pcb"
done


main=工程/Pro21_c50/Pro21_c50.kicad_pcb
"$KC" pcb export step --no-board-body --component-filter J2 -o 结构/J2.step "$main"
"$KC" pcb export glb -o c.glb "$main"
"$KC" pcb export glb -o l.glb 工程/Link51/Link51.kicad_pcb
for script in extract layers follow;do "$KP" "$script.py";done
for script in production verify geometry individual windows closeout fold clearance probes secondary returns power check bundle scene;do
  echo "$script"
  python3 "$script.py"
done

python3 - <<'END'
from production import *
a=rows('审查/E回流.csv')
rr=[r for r in a if r['对C']=='退化']
print('D03 residual',len(rr),'M03 HOLD')
if rr or any(q['对C']in ('新增','转层或移除') for q in a):raise SystemExit(2)
END
